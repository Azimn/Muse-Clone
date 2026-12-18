import unittest
from commitment_guard import admit

class CommitmentGuardTests(unittest.TestCase):
    def test_tight(self):
        self.assertFalse(admit(635,340,365).allowed)
    def test_ample(self):
        self.assertTrue(admit(950,340,365).allowed)
    def test_expensive_future(self):
        self.assertFalse(admit(827,340,558).allowed)
    def test_guaranteed_refill(self):
        self.assertTrue(admit(635,340,365,340).allowed)
    def test_future_grant_cannot_fund_current_work(self):
        self.assertFalse(admit(300,340,365,500).allowed)
    def test_unknown_demand(self):
        self.assertFalse(admit(2000,340,None).allowed)
    def test_exact_fit(self):
        self.assertEqual(admit(705,340,365).slack_after_optional_and_commitment,0)
        self.assertTrue(admit(705,340,365).allowed)
    def test_no_commitment(self):
        self.assertTrue(admit(340,340,0).allowed)
    def test_invalid_amount(self):
        for bad in (True,-1,2.5):
            with self.assertRaises(ValueError):
                admit(bad,340,365)
            with self.assertRaises(ValueError):
                admit(500,340,bad)

if __name__ == "__main__":
    unittest.main()
