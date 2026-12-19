"""python -m unittest tests.test_million"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import million  # noqa: E402


class Million(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = million.summary()
        cls.by = {l["key"]: l for l in cls.s["levers"]}

    def test_base_figures_match_docs_figures(self):
        # docs/figures.md: never billed in 12 months, Lyon parts not charged, warranties not claimed
        self.assertAlmostEqual(self.by["unbilled"]["base"], 130_791, delta=500)
        self.assertEqual(self.by["lyon_parts"]["count"], 382)
        self.assertEqual(self.by["warranty"]["count"], 99)

    def test_rates_are_shares_and_marked(self):
        for l in self.s["levers"]:
            self.assertTrue(0 <= l["rate"] <= 1, l["key"])
            self.assertIn(l["status"], ("screen", "code", "todo"))
            self.assertTrue(l["source"])

    def test_new_contracts_count_the_gain_not_the_fee(self):
        from app import revenue
        g = revenue.guarantee_test()
        self.assertEqual(self.by["prospects"]["base"], round(g["revenue_contract"] - g["revenue_per_visit"]))
        self.assertLess(self.by["prospects"]["base"], g["fees"])

    def test_first_vans_of_the_new_kit_fit_under_the_spending_limit(self):
        from app import kit
        s, sites = self.by["van_kit"]["switch"], {x["name"]: x for x in kit.proposal()["sites"]}
        self.assertEqual(s["cost"], sum(x["switch_buy"] for x in sites.values()))
        self.assertGreater(s["cost"], s["limit"])  # all the vans at once need approval
        site = sites[s["first"]["site"]]
        van = site["switch_buy"] / site["vans"]
        self.assertGreater(s["first"]["vans"], 0)
        self.assertLessEqual(s["first"]["cost"], s["limit"])
        self.assertGreater(s["first"]["cost"] + van, s["limit"])  # one more van would not fit

    def test_cash_is_kept_out_of_the_yearly_levers(self):
        self.assertEqual({c["key"] for c in self.s["cash"]}, {"to_bill", "overdue"})
        self.assertFalse({"to_bill", "overdue"} & set(self.by))


if __name__ == "__main__":
    unittest.main()
