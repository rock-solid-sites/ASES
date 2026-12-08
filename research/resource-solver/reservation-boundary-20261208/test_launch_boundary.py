"""Independent expected outcomes for the pinned mock-only Control reference."""
import tempfile
import time
import unittest
from pathlib import Path
from control import Control, MockLauncher, Rejected, run_mock

class Boundary(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p=Path(self.tmp.name)
        self.c=Control(p/"authority.db")
        self.mock=MockLauncher(p/"provider.db")
        self.t=int(time.time())
        self.register("cpu",100,self.t,10)
        self.register("disk",500,self.t,100)
    def register(self,id,allowance,stamp,ttl):
        self.c.register_bucket(bucket_id=id,account="fixture",provider="mock",product="codespace",period="synthetic",unit=id,allowance=allowance,observed_at=stamp,ttl_seconds=ttl)
    def quote(self,stamp,claims=None):
        return self.c.quote(claims=claims or {"cpu":40,"disk":100},estimate={"wall_minutes":45},account="fixture",now=stamp)
    def authorize(self):
        q=self.quote(self.t)
        self.assertTrue(q["eligible"])
        self.c.reserve(job_id="job",attempt_id="attempt",quote=q,account="fixture",now=self.t,reservation_ttl=120)
        return self.c.acknowledge("job",snapshot_digest=q["snapshot_digest"],expires_at=self.t+100)["token"]
    def refresh(self,id,allowance,price):
        self.c.refresh_bucket(bucket_id=id,allowance=allowance,price_micros=price,observed_at=self.t+1,ttl_seconds=100,evidence="synthetic changed contract")
    def reject(self,token,stamp):
        with self.assertRaises(Rejected):
            run_mock(self.c,self.mock,"job",token,now=stamp)
        self.assertEqual(self.c.status("job")["job"]["state"],"AUTHORIZED")
        self.assertIsNone(self.mock.lookup("attempt"))
        self.assertFalse(any(e["kind"]=="LAUNCH_PENDING" for e in self.c.events("job")))
        balances={r["id"]:r for r in self.c.snapshot(now=stamp)["buckets"]}
        self.assertEqual(balances["cpu"]["reserved"],40)
        self.assertEqual(balances["disk"]["reserved"],100)
    def test_future_observation(self):
        self.register("future",100,self.t+1,100)
        self.assertFalse(self.quote(self.t,{"future":1})["eligible"])
        self.assertTrue(self.quote(self.t+1,{"future":1})["eligible"])
    def test_ttl_exact_boundary(self):
        self.assertTrue(self.quote(self.t+9)["eligible"])
        self.assertFalse(self.quote(self.t+10)["eligible"])
    def test_stale_after_ack(self):
        token=self.authorize()
        self.reject(token,self.t+10)
        self.c.finalize("job",state="CANCELLED",event_id="cancel")
        self.assertEqual(self.c.status("job")["job"]["state"],"CANCELLED")
    def test_shrink_after_ack(self):
        token=self.authorize()
        self.refresh("cpu",39,0)
        self.reject(token,self.t+1)
    def test_unknown_price_after_ack(self):
        token=self.authorize()
        self.refresh("cpu",100,None)
        self.reject(token,self.t+1)
    def test_changed_price_after_ack(self):
        token=self.authorize()
        self.refresh("cpu",100,1)
        self.reject(token,self.t+1)
    def test_late_external_debit_after_ack(self):
        token=self.authorize()
        self.c.provider_report(report_id="late",bucket_id="cpu",cumulative=61,observed_at=self.t+1)
        self.reject(token,self.t+1)
    def test_fresh_unchanged_launch(self):
        token=self.authorize()
        self.assertIsNotNone(run_mock(self.c,self.mock,"job",token,now=self.t+9))
        self.assertEqual(self.c.status("job")["job"]["state"],"RUNNING")
    def test_harmless_refresh_does_not_revoke(self):
        token=self.authorize()
        self.refresh("cpu",110,0)
        self.assertIsNotNone(run_mock(self.c,self.mock,"job",token,now=self.t+1))
    def test_unrelated_bucket_change_does_not_revoke(self):
        token=self.authorize()
        self.register("another",20,self.t+1,100)
        self.assertIsNotNone(run_mock(self.c,self.mock,"job",token,now=self.t+1))
