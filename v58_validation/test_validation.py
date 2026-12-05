import unittest
from validation import context_screen, approval_gate, circular_block_ci, capital_path

class ValidationTests(unittest.TestCase):
    def row(self):
        return dict(n=100,pnl_disc=12,pnl_val=10,pnl_res=8,pnl_ex_top1=20,pnl_ex_lottery=25,q_bh_matriz=.8,clase_A_J="B_candidate")
    def test_cost_bound(self):
        r=context_screen(self.row())
        self.assertEqual(r["worst_period_cost_lower_bound"],4)
        self.assertEqual(r["separate_exclusion_cost_min"],16)
        self.assertFalse(r["adjusted_pass"])
    def test_missing(self):
        r=self.row(); del r["pnl_res"]; self.assertFalse(context_screen(r)["eligible"])
    def test_anomaly(self):
        r=self.row(); r["clase_A_J"]="I_anomaly"; self.assertFalse(context_screen(r)["eligible"])
    def test_negative_period(self):
        r=self.row(); r["pnl_val"]=-1; self.assertFalse(context_screen(r)["eligible"])
    def test_small_sample(self):
        r=self.row(); r["n"]=20; self.assertFalse(context_screen(r)["eligible"])
    def test_gate_no_independent(self):
        r=approval_gate(independent=False,verified_execution=True,reconciled=True,economic_ci_low=.1,adjusted_p=.01,stress_ev=.05,solvent=True)
        self.assertFalse(r["passes_research_gate"])
    def test_gate_missing(self):
        r=approval_gate(independent=True,verified_execution=True,reconciled=True,economic_ci_low=None,adjusted_p=.01,stress_ev=.05,solvent=True)
        self.assertFalse(r["passes_research_gate"])
    def test_gate_valid(self):
        r=approval_gate(independent=True,verified_execution=True,reconciled=True,economic_ci_low=.1,adjusted_p=.01,stress_ev=.05,solvent=True)
        self.assertTrue(r["passes_research_gate"])
    def test_bootstrap_constant(self):
        self.assertEqual(circular_block_ci([2.]*20,block=4,reps=100),(2.,2.,2.))
    def test_capital_diagnostic(self):
        r=capital_path([(1,-99),(1,-2)])
        self.assertEqual(r["first_insufficient_index"],1)
        self.assertEqual(r["minimum"],-1)
if __name__=="__main__":
    unittest.main()
