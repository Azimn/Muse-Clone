from pathlib import Path
import tempfile
import unittest
from resource_ledger import Ledger, advisory, estimate, simple_policy


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"ledger.sqlite"
        self.l=Ledger(self.path)
        self.l.grant("initial",100)

    def test_hard_limit_and_exact_receipt(self):
        self.assertFalse(self.l.reserve("bad","work",101))
        self.assertTrue(self.l.reserve("good","work",60))
        self.assertEqual(self.l.remaining(),40)
        self.assertTrue(self.l.settle("good",45))
        self.assertEqual(self.l.remaining(),55)
        self.assertEqual(self.l.history("work"),[45])

    def test_replay_no_double_spend(self):
        self.l.reserve("a","small",40)
        self.l.settle("a",32)
        self.assertFalse(self.l.grant("initial",100))
        self.assertFalse(self.l.reserve("a","small",40))
        self.assertFalse(self.l.settle("a",32))
        self.assertEqual(self.l.remaining(),68)
        with self.assertRaises(ValueError):
            self.l.settle("a",33)

    def test_crash_pending_reservation_and_restart(self):
        self.l.reserve("pending","large",90)
        r=Ledger(self.path)
        self.assertEqual(r.remaining(),10)
        self.assertFalse(r.reserve("next","small",11))
        self.assertFalse(r.reserve("pending","large",90))
        self.assertEqual(r.history("large"),[])

    def test_refill_only_actual_grant(self):
        self.l.reserve("a","small",100)
        self.l.settle("a",100)
        self.assertEqual(self.l.remaining(),0)
        self.assertTrue(self.l.grant("renew",30))
        self.assertEqual(self.l.remaining(),30)
        self.assertFalse(self.l.grant("renew",30))

    def test_invalid_usage_and_conflicts(self):
        self.l.reserve("a","small",20)
        with self.assertRaises(ValueError):
            self.l.settle("a",21)
        with self.assertRaises(ValueError):
            self.l.grant("initial",101)
        with self.assertRaises(ValueError):
            self.l.settle("unknown",1)
        self.assertEqual(self.l.remaining(),80)

    def test_unknown_is_unknown(self):
        self.assertIsNone(estimate([]))
        self.assertIsNone(advisory(100,[],[20]).pressure)

    def test_same_stock_different_measured_history(self):
        low=advisory(100,[30],[35])
        high=advisory(100,[70],[60])
        self.assertEqual(low.pressure,0)
        self.assertGreater(high.pressure,0)
        self.assertEqual(simple_policy(low,100),"WORK")
        self.assertEqual(simple_policy(high,100),"SKIP")

    def test_future_grant_is_forecast_only(self):
        a=advisory(100,[60],[80],50)
        self.assertEqual(a.pressure,0)
        self.assertEqual(self.l.remaining(),100)
        self.assertFalse(self.l.reserve("too_much","small",101))

    def test_recent_history_not_idle_time(self):
        self.assertEqual(estimate([100,10,20,30]),20)
        self.assertEqual(self.l.remaining(),100)
        self.assertEqual(Ledger(self.path).remaining(),100)


if __name__ == "__main__":
    unittest.main()
