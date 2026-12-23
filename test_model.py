import unittest
from model import Day, scenario, simulate, metrics

class TestReservoir(unittest.TestCase):
    def test_balance_and_bounds(self):
        for drought in (False, True):
            for policy in ("priority","proportional"):
                rows = simulate(scenario(drought), policy)
                self.assertTrue(all(abs(r["balance_error"]) < 1e-9 for r in rows))
                self.assertTrue(all(0<=r["storage"]<=120+1e-9 for r in rows))
                self.assertTrue(all(r["municipal_release"]<=r["municipal_demand"]+1e-9 for r in rows))
                self.assertTrue(all(r["irrigation_release"]<=r["irrigation_demand"]+1e-9 for r in rows))
    def test_allocation(self):
        days=[Day(0,0,10,10)]
        p=simulate(days,"priority",initial=30)[0]
        q=simulate(days,"proportional",initial=30)[0]
        self.assertEqual((p["municipal_release"],p["irrigation_release"]),(10,0))
        self.assertEqual((q["municipal_release"],q["irrigation_release"]),(5,5))
    def test_drought(self):
        for sector in ("municipal","irrigation"):
            self.assertLessEqual(metrics(simulate(scenario(True),"proportional"),sector)["volumetric_supply"],
                                 metrics(simulate(scenario(False),"proportional"),sector)["volumetric_supply"])

if __name__=="__main__": unittest.main()
