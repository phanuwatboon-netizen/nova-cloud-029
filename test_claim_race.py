import unittest
from claim_race import *


class ClaimRace(unittest.TestCase):
    def starts(self, claims, wait, **k):
        return [m for m in claims if claimant_starts(m, claims, wait, **k) is not None]

    def test_each_sees_only_own_claim_double_start(self):
        self.assertEqual(self.starts({"B": (0, 4), "C": (1, 4)}, 0), ["B", "C"])

    def test_equal_time_visible_one_winner(self):
        self.assertEqual(self.starts({"B": (1, 0), "C": (1, 0)}, 0), ["B"])

    def test_equal_time_not_visible_double_start(self):
        self.assertEqual(self.starts({"B": (1, 2), "C": (1, 2)}, 0), ["B", "C"])

    def test_late_listing_double_start(self):
        self.assertEqual(self.starts({"B": (0, 9), "C": (1, 0)}, 4), ["B", "C"])

    def test_wait_at_least_lag_bound_has_one_winner_always(self):
        for bound in range(6):
            n, two, none = double_starts(bound, bound)
            self.assertEqual((two, none), (0, 0), bound)

    def test_wait_below_lag_bound_can_double(self):
        for bound in range(1, 6):
            self.assertGreater(double_starts(bound - 1, bound)[1], 0, bound)

    def test_old_owner_returns_before_claim_is_visible(self):
        claims = {"B": (0, 4)}
        self.assertEqual(claimant_starts("B", claims, 4), 4)
        self.assertEqual(old_owner_starts(3, 0, claims), 3)

    def test_old_owner_sees_claim_and_stops(self):
        self.assertIsNone(old_owner_starts(4, 0, {"B": (0, 4)}))

    def test_waiting_does_not_fence_old_owner(self):
        self.assertGreater(owner_return_doubles(4, 4, 0)[1], 0)
        self.assertGreater(owner_return_doubles(4, 0, 6)[1], 0)

    def test_unprovable_is_hold(self):
        self.assertEqual(decide(None, 99, True), "HOLD")
        self.assertEqual(decide(4, 3, True), "HOLD")
        self.assertEqual(decide(4, 4, False), "HOLD")
        self.assertEqual(decide(4, 4, True), "START_ALLOWED")

    def test_stop_blocks_everyone(self):
        for stop in ("ACTIVE", "UNKNOWN"):
            self.assertEqual(self.starts({"B": (0, 0), "C": (1, 0)}, 0, stop=stop), [])
            self.assertIsNone(old_owner_starts(0, 0, {}, stop=stop))

    def test_expiry_blocks_everyone(self):
        self.assertEqual(self.starts({"B": (EXPIRY, 0)}, 1), [])
        self.assertEqual(self.starts({"B": (EXPIRY, 0)}, 0), ["B"])
        self.assertIsNone(old_owner_starts(EXPIRY, 1, {}))


if __name__ == "__main__":
    unittest.main()
