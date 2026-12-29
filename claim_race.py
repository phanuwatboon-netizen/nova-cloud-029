"""OFFLINE model of claim races when a shared folder has no atomic lock.

Synthetic data only. Times are abstract integer ticks. A claim created at t is
visible to its writer at once and to everyone else at t + lag.
"""
from itertools import product

EXPIRY = 20


def claimant_starts(me, claims, wait, stop="CLEAR", expiry=EXPIRY):
    """Start tick for `me`, or None. claims: {name: (created, lag)}; ties break by name."""
    check = claims[me][0] + wait
    if stop != "CLEAR" or check > expiry:
        return None
    seen = [(c, n) for n, (c, lag) in claims.items() if n == me or c + lag <= check]
    return check if min(seen)[1] == me else None


def old_owner_starts(check, pause, claims, stop="CLEAR", expiry=EXPIRY):
    """Old owner looks for claims at `check`, then starts `pause` ticks later."""
    if stop != "CLEAR" or check + pause > expiry:
        return None
    return None if any(c + lag <= check for c, lag in claims.values()) else check + pause


def decide(lag_bound, wait, owner_fenced):
    """START only when single ownership is provable; otherwise HOLD."""
    proven = lag_bound is not None and wait >= lag_bound and owner_fenced
    return "START_ALLOWED" if proven else "HOLD"


def two_claimant_cases(max_lag):
    for b, c, lb, lc in product(range(4), range(4), range(max_lag + 1), range(max_lag + 1)):
        yield {"B": (b, lb), "C": (c, lc)}


def double_starts(wait, max_lag):
    """(cases, cases with two starts, cases with no start) for two claimants."""
    n = two = none = 0
    for claims in two_claimant_cases(max_lag):
        k = sum(claimant_starts(m, claims, wait) is not None for m in claims)
        n, two, none = n + 1, two + (k > 1), none + (k == 0)
    return n, two, none


def owner_return_doubles(wait, max_lag, max_pause):
    """One claimant plus the old owner coming back: (cases, double starts)."""
    n = two = 0
    for created, lag, check, pause in product(range(4), range(max_lag + 1), range(12), range(max_pause + 1)):
        claims = {"B": (created, lag)}
        n += 1
        two += (claimant_starts("B", claims, wait) is not None
                and old_owner_starts(check, pause, claims) is not None)
    return n, two


if __name__ == "__main__":
    print("two claimants, lag 0..4  (cases, double, none)")
    for w in range(6):
        print(f"  wait={w}:", double_starts(w, 4))
    print("old owner returns, lag 0..4  (cases, double)")
    for w, p in ((0, 0), (4, 0), (4, 6)):
        print(f"  wait={w} pause<= {p}:", owner_return_doubles(w, 4, p))
