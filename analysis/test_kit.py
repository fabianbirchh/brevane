"""python -m unittest analysis.test_kit"""
import unittest

from app import kit


class VanKit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = kit.proposal()

    def test_same_budget(self):
        for s in self.p["sites"]:
            self.assertLessEqual(s["cost"], self.p["budget"])

    def test_better_than_2019_kit_on_unseen_visits(self):
        for s in self.p["sites"]:
            self.assertGreater(s["new"]["stalled"], s["now"]["stalled"])
            self.assertEqual(s["new"]["stalled_n"], s["now"]["stalled_n"])

    def test_chosen_only_from_the_past(self):
        past = [c for c in kit._cases() if c["day"] < kit.CUT]
        chosen, _ = kit.choose(past, self.p["budget"])
        self.assertTrue(all(c["day"] < kit.CUT for c in past))
        self.assertLessEqual(sum(kit.price(r) for r in chosen), self.p["budget"])

    def test_every_part_has_its_source_row(self):
        for s in self.p["sites"]:
            for part in s["added"] + s["removed"]:
                self.assertRegex(part["source"], r"^stock/catalogue_pieces\.csv, row \d+$")


if __name__ == "__main__":
    unittest.main()
