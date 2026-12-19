"""python -m unittest tests.test_follow. No network or AI calls."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: E402


class FollowUps(unittest.TestCase):
    def setUp(self):
        self.log, self.sent = list(core.log), dict(core.sent)

    def tearDown(self):
        core.log[:] = self.log
        core.sent.clear()
        core.sent.update(self.sent)
        for r in core.requests.values():
            r.pop("extras", None)

    def test_leak_checks_on_a_planned_route_come_first(self):
        f = core.follow()["fgas"]
        self.assertGreater(f["nearby"], 0)
        flags = [bool(x["visit"]) for x in f["top"]]
        self.assertEqual(flags, sorted(flags, reverse=True))  # all planned visits before the others

    def test_adding_a_leak_check_to_a_visit_is_logged(self):
        x = next(x for x in core.follow()["fgas"]["top"] if x["visit"])
        core.follow_up("fgas", x["machine"])
        self.assertIn(x["machine"], core.requests[x["visit"]["id"]]["extras"])
        self.assertEqual(core.log[-1]["action"], "leak_check_added")
        row = next(y for y in core.follow()["fgas"]["top"] if y["machine"] == x["machine"])
        self.assertEqual(row["done"], "leak_check_added")

    def test_renewal_sent_is_logged_and_shown(self):
        x = core.follow()["renewals"]["top"][0]
        self.assertGreaterEqual(x["days_left"], 0)
        core.follow_up("renewal", x["contract"])
        self.assertEqual(core.log[-1]["action"], "renewal_sent")
        self.assertEqual(core.follow()["renewals"]["top"][0]["done"], "renewal_sent")

    def test_unknown_ids_are_refused(self):
        with self.assertRaises(KeyError):
            core.follow_up("renewal", "CT-NONE")
        with self.assertRaises(ValueError):
            core.follow_up("other", "x")


if __name__ == "__main__":
    unittest.main()
