import unittest
from handoff_sim import *
O=dict(sent=T("10:00:00"),ack_by=T("10:15:00"),expires=T("12:00:00"),owner="A")
def E(t,k,s="A",f="f"): return (T(t),k,s,f)
class H(unittest.TestCase):
    def c(s,ev,now,st,ow="A",note=None,**k):
        r=evaluate(O,ev,T(now),**k); s.assertEqual(r[:2],(st,ow)); 
        if note: s.assertTrue(any(n.startswith(note) for n in r[2]),r[2])
        return r
    def test_01_normal(s): s.c([E("10:01:00","ACK"),E("10:02:00","START"),E("10:30:00","RESULT")],"11:00:00","RESULT")
    def test_02_wait(s): s.c([],"10:15:00","SENT")
    def test_03_ack_timeout(s): s.c([],"10:15:01","ACK_TIMEOUT")
    def test_04_ack_is_not_start(s): s.c([E("10:01:00","ACK")],"11:00:00","ACKED")
    def test_05_late_ack(s): s.c([E("10:40:00","ACK")],"11:00:00","ACKED",note="late_ack:0:25:00")
    def test_06_owner_ended_successor(s): s.c([E("10:20:00","CLAIM","B"),E("10:20:05","ACK","B"),E("10:20:06","START","B")],"11:00:00","STARTED","B")
    def test_07_two_claims_one_wins(s): s.c([E("10:20:00","CLAIM","C","f2"),E("10:20:00","CLAIM","B","f1")],"11:00:00","ACK_TIMEOUT","B","claim_rejected:C")
    def test_08_early_claim(s): s.c([E("10:10:00","CLAIM","B")],"10:11:00","SENT","A","claim_rejected")
    def test_09_claim_after_ack(s): s.c([E("10:16:00","ACK"),E("10:20:00","CLAIM","B")],"11:00:00","ACKED","A","claim_rejected")
    def test_10_ack_without_claim(s): s.c([E("10:20:00","ACK","B")],"11:00:00","ACK_TIMEOUT","A","ACK_not_owner")
    def test_11_old_owner_returns(s): s.c([E("10:20:00","CLAIM","B"),E("10:21:00","START","B"),E("10:30:00","START","A")],"11:00:00","STARTED","B","START_not_owner:A")
    def test_12_expired_not_run(s): s.c([E("12:00:01","START")],"12:30:00","EXPIRED_NOT_STARTED",note="start_after_expiry")
    def test_13_result_timeout(s): s.c([E("10:05:00","START")],"12:00:01","TIMEOUT_RESULT")
    def test_14_duplicate_result(s): s.c([E("10:05:00","START"),E("10:30:00","RESULT"),E("10:31:00","RESULT","A","g")],"11:00:00","RESULT",note="duplicate_result")
    def test_15_stop(s): s.c([E("10:05:00","START")],"11:00:00","STOPPED",stop="ACTIVE")
    def test_16_stop_unreadable(s): s.c([],"11:00:00","HOLD_STOP_UNREADABLE",stop="UNKNOWN")
    def test_17_bad_checkpoint(s): s.c([E("10:20:00","CLAIM","B")],"11:00:00","HOLD_BAD_CHECKPOINT",ckpt_ok=False)
    def test_18_claim_after_expiry(s): s.c([E("12:01:00","CLAIM","B")],"12:30:00","EXPIRED_NOT_STARTED","A","claim_after_expiry")
    def test_19_result_without_start(s): s.c([E("10:05:00","ACK"),E("10:30:00","RESULT")],"11:00:00","ACKED",note="result_without_start")
unittest.main(verbosity=1)
