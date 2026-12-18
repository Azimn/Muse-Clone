from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest
from wake_gap import Wake, WakeGap

class TestWakeGap(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/"sandbox.sqlite"
        self.w = WakeGap(self.path)
        self.t = 1_800_000_000

    def seed(self):
        self.w.record(Wake("run-1",self.t), now=self.t)

    def check(self, minutes, **options):
        return self.w.check(now=self.t+minutes*60, **({"is_active":False}|options))

    def test_no_verified_baseline(self):
        self.assertEqual(self.check(500)["state"],"unknown_no_verified_baseline")

    def test_threshold_and_one_request(self):
        self.seed()
        self.assertEqual(self.check(89)["state"],"quiet")
        self.assertEqual(self.check(90)["state"],"request_queued")
        self.assertEqual(self.check(300)["state"],"already_pending")
        self.assertEqual(len(self.w.pending()),1)

    def test_duplicate_and_conflicting_receipts(self):
        self.seed()
        self.assertFalse(self.w.record(Wake("run-1",self.t),now=self.t))
        with self.assertRaises(ValueError):
            self.w.record(Wake("run-1",self.t-1),now=self.t)

    def test_no_request_while_active_paused_or_unknown(self):
        self.seed()
        self.assertEqual(self.check(90,is_active=True)["state"],"active_or_activity_unknown")
        self.assertEqual(self.check(90,is_active=None)["state"],"active_or_activity_unknown")
        self.assertEqual(self.check(90,paused=True)["state"],"suppressed_by_controls")
        self.assertEqual(self.check(90,permitted=False)["state"],"suppressed_by_controls")
        self.assertEqual(self.w.pending(),[])

    def test_restart_and_exact_acceptance(self):
        self.seed()
        self.check(95)
        r=WakeGap(self.path)
        key=r.pending()[0]["id"]
        self.assertTrue(r.acknowledge(key,"turn-1"))
        self.assertFalse(r.acknowledge(key,"turn-1"))
        with self.assertRaises(ValueError):
            r.acknowledge(key,"turn-2")
        self.assertEqual(WakeGap(self.path).pending(),[])
        self.assertEqual(self.check(150)["state"],"already_accepted")

    def test_new_verified_wake_cancels_stale_and_rearms(self):
        self.seed()
        self.check(90)
        self.w.record(Wake("run-2",self.t+6000),now=self.t+6000)
        self.assertEqual(self.w.pending(),[])
        self.assertFalse(self.w.acknowledge("wake-gap:run-1","stale"))
        self.assertEqual(self.check(189)["state"],"quiet")
        self.assertEqual(self.check(190)["request_id"],"wake-gap:run-2")

    def test_out_of_order_completion_does_not_rearm(self):
        self.seed()
        self.check(90)
        self.w.record(Wake("older",self.t-1),now=self.t+6000)
        self.assertEqual(self.check(100)["state"],"already_pending")
        self.assertEqual(len(self.w.pending()),1)

    def test_bad_time(self):
        self.seed()
        self.assertEqual(self.check(-1)["state"],"unknown_clock_before_receipt")
        with self.assertRaises(ValueError):
            self.w.record(Wake("future",self.t+42),now=self.t)

    def test_concurrent_pager_checks(self):
        self.seed()
        with ThreadPoolExecutor(max_workers=2) as pool:
            states=list(pool.map(lambda _:self.check(90)["state"],range(2)))
        self.assertEqual(sorted(states),["already_pending","request_queued"])
        self.assertEqual(len(self.w.pending()),1)

if __name__=="__main__":
    unittest.main()
