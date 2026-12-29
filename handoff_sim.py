"""OFFLINE model of ACK/START/RESULT/TIMEOUT and thread handoff. Not a live receiver."""
from datetime import datetime, timedelta
def T(s): return datetime.strptime("2026-12-29 "+s, "%Y-%m-%d %H:%M:%S")
def evaluate(o, events, now, stop="CLEAR", ckpt_ok=True):
    """o: sent, ack_by, expires, owner. events: (time, kind, session, file_id). Returns state, owner, notes."""
    ev = sorted((e for e in events if e[0] <= now), key=lambda e: (e[0], e[3]))
    notes, owner = [], o["owner"]
    if stop == "ACTIVE": return "STOPPED", owner, notes
    if stop != "CLEAR": return "HOLD_STOP_UNREADABLE", owner, notes
    ack = start = result = None
    for t, k, s, _ in ev:
        if k == "CLAIM":
            if s == owner: continue
            if t > o["expires"]: notes.append("claim_after_expiry"); continue
            if ack or t <= o["ack_by"] or owner != o["owner"]: notes.append("claim_rejected:"+s); continue
            if not ckpt_ok: return "HOLD_BAD_CHECKPOINT", owner, notes
            owner = s
        elif s != owner: notes.append(f"{k}_not_owner:{s}")
        elif k == "ACK" and not ack:
            ack = t
            if t > o["ack_by"]: notes.append("late_ack:"+str(t-o["ack_by"]))
        elif k == "START":
            if t > o["expires"]: notes.append("start_after_expiry")
            elif start: notes.append("duplicate_start")
            else: start = t
        elif k == "RESULT":
            if result: notes.append("duplicate_result")
            elif not start: notes.append("result_without_start")
            else:
                result = t
                if t > o["expires"]: notes.append("late_result")
    if result: st = "RESULT"
    elif now > o["expires"]: st = "TIMEOUT_RESULT" if start else "EXPIRED_NOT_STARTED"
    elif start: st = "STARTED"
    elif ack: st = "ACKED"
    elif now > o["ack_by"]: st = "ACK_TIMEOUT"
    else: st = "SENT"
    return st, owner, notes
