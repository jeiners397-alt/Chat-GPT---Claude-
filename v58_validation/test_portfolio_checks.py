import unittest
from portfolio_checks import *
class PortfolioChecks(unittest.TestCase):
    def test_frontier(self):
        self.assertEqual(frontier([(1,2),(2,1),(4,5)]),[(2,1),(4,5)])
    def test_dd(self):
        self.assertEqual(maximum_drawdown([2,-1,-3,4]),4)
    def test_initial_loss(self):
        self.assertEqual(maximum_drawdown([-2,1]),2)
    def test_future(self):
        self.assertFalse(context_matches("BAJ","BAJ",1001,1000))
    def test_stale(self):
        self.assertFalse(context_matches("BAJ","BAJ",0,600001))
    def test_valid(self):
        self.assertTrue(context_matches("BAJ","BAJ",999,1000))
    def test_missing(self):
        self.assertFalse(context_matches("ND","ND",999,1000))
    def test_config(self):
        c=dict(mode="PAPER_ONLY",real_enabled=False,archived_wallets=[],daily_order_limit=None,wallets=[dict(id="X",archived=False)],telegram_roles=["general","observation"])
        self.assertTrue(check_experimental_config(c))
        c["real_enabled"]=True
        self.assertFalse(check_experimental_config(c))
    def test_no_archive(self):
        c=dict(mode="PAPER_ONLY",real_enabled=False,archived_wallets=["X"],daily_order_limit=None,wallets=[dict(id="X",archived=True)],telegram_roles=["general","observation"])
        self.assertFalse(check_experimental_config(c))
