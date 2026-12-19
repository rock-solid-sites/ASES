import datetime as dt
import json
import os
import tempfile
import unittest
from pathlib import Path
from live_observation_v0 import observation, classify, fresh, save_snapshot, github_usage, gitlab_usage, cloudflare_entitlements, modal_usage

NOW = dt.datetime(2026,12,8,8,tzinfo=dt.timezone.utc)

class ObservationTests(unittest.TestCase):
    def test_errors_do_not_become_zero(self):
        for status, expected in [(401,"unauthorized"),(403,"forbidden"),(429,"rate_limited"),(503,"unavailable"),(200,"invalid_response")]:
            self.assertEqual(classify(status,False),expected)
            row=observation("github","a","billing","source",status,None,NOW)
            self.assertIsNone(row["remaining"])
            self.assertIsNone(row["data"])
            self.assertFalse(row["admission_authority"])
    def test_empty_observed_is_not_remaining(self):
        row=observation("github","a","billing","source",200,[],NOW)
        self.assertEqual(row["status"],"observed")
        self.assertEqual(row["data"],[])
        self.assertIsNone(row["remaining"])
    def test_freshness_boundary(self):
        row=observation("github","a","billing","source",200,{},NOW)
        self.assertTrue(fresh(row,NOW+dt.timedelta(seconds=1),3600))
        self.assertFalse(fresh(row,NOW+dt.timedelta(hours=1),3600))
        self.assertFalse(fresh(row,NOW-dt.timedelta(seconds=1),3600))
        self.assertFalse(fresh(observation("github","a","billing","source",403,None,NOW),NOW,3600))
    def test_github_identity_and_missing_usage(self):
        v={"user":"owner","timePeriod":{"year":2026,"month":12},"usageItems":[]}
        self.assertIsNotNone(github_usage(v,"owner"))
        self.assertIsNone(github_usage(v,"another"))
        self.assertIsNone(github_usage({"user":"owner"},"owner"))
        v["usageItems"]=[{"sku":"actions","product":"Actions","grossQuantity":0,"unitType":"minutes","secret":"do not retain"}]
        self.assertEqual(github_usage(v,"owner")["usageItems"][0]["grossQuantity"],0)
        self.assertNotIn("secret",github_usage(v,"owner")["usageItems"][0])
    def test_gitlab_missing_and_zero_distinct(self):
        self.assertIsNone(gitlab_usage({"id":1}))
        self.assertEqual(gitlab_usage({"id":1,"ci_minutes_usage":{"monthly_minutes_used":0}})["monthly_minutes_used"],0)
        self.assertNotIn("remaining",gitlab_usage({"id":1,"ci_minutes_usage":{"monthly_minutes_used":0}}))
    def test_cloudflare_error_and_empty(self):
        self.assertIsNone(cloudflare_entitlements({"success":False,"result":[]}))
        self.assertEqual(cloudflare_entitlements({"success":True,"result":[]}),[])
        self.assertIsNone(cloudflare_entitlements({"success":True,"result":[{}]}))
    def test_modal_requires_report_shape(self):
        self.assertIsNone(modal_usage({"unexpected":"value"}))
        self.assertIsNotNone(modal_usage({"metered_cost":"0","billed_cost":"0","adjustments":{},"metered_cost_breakdown":{}}))
    def test_private_atomic_snapshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"private"
            a=save_snapshot(root,{"status":"first"})
            b=save_snapshot(root,{"status":"second"})
            self.assertNotEqual(a,b)
            self.assertEqual(json.loads(a.read_text()),{"status":"first"})
            self.assertEqual(json.loads(b.read_text()),{"status":"second"})
            self.assertEqual(os.stat(root).st_mode & 0o777,0o700)
            self.assertEqual(os.stat(a).st_mode & 0o777,0o600)

class GetTests(unittest.TestCase):
    def test_mistral_origins_allowed_through_standard_transport(self):
        from unittest import mock
        import urllib.request
        import live_observation_v0 as lo
        captured={}
        class FakeResponse:
            status=200
            def __enter__(self): return self
            def __exit__(self,*a): return False
            def read(self,n): return b'{"plan_name":"FREE"}'
        class FakeOpener:
            def open(self,req,timeout=None):
                captured["url"]=req.full_url
                captured["headers"]=dict(req.header_items())
                return FakeResponse()
        with mock.patch.object(urllib.request,"build_opener",lambda *a,**k: FakeOpener()):
            for url in ("https://api.mistral.ai/v1/billing/subscription","https://console.mistral.ai/api/vibe/whoami"):
                code,data=lo.get(url,"fixture-token")
                self.assertEqual(code,200)
                self.assertEqual(data,{"plan_name":"FREE"})
            self.assertEqual(captured["headers"].get("Authorization"),"Bearer fixture-token")
            with self.assertRaises(ValueError): lo.get("https://evil.example/x","fixture-token")

class CollectTests(unittest.TestCase):
    def _run_collect(self, extra_cfg):
        from unittest import mock
        import live_observation_v0 as lo
        from test_mistral_observation_v1 import FIXTURE_RESPONSES, SECRET_REF
        tmp=tempfile.TemporaryDirectory()
        p=Path(tmp.name); root=p/"obs"
        inv=p/"inv.json"; inv.write_text(json.dumps({"records":[]}))
        cfg={"version":0,"inventory_metadata":{"vault_entries":0,"provider_counts":{},"observed_at":None}}
        cfg.update(extra_cfg)
        b=p/"bindings.json"; b.write_text(json.dumps(cfg)); b.chmod(0o600)
        def fake_get(url,token):
            if not token: return (None,None)
            return FIXTURE_RESPONSES.get(url,(None,None))
        with mock.patch.object(lo,"fetch_secret",lambda ref:"fixture-token" if ref else None), \
             mock.patch.object(lo,"get",fake_get):
            lo.collect(root,inv,b)
        snap=max(root.glob("*.json"),key=lambda x:x.name)
        return tmp, json.loads(snap.read_text())
    def test_collect_includes_mistral_when_bound(self):
        from test_mistral_observation_v1 import SECRET_REF
        tmp,doc=self._run_collect({"mistral":SECRET_REF})
        mrows=[r for r in doc["observations"] if r["provider"]=="mistral"]
        self.assertEqual({r["kind"] for r in mrows},{"identity","subscription","allowance"})
        self.assertTrue(all(r["status"]=="observed" for r in mrows))
        self.assertEqual({r["account"] for r in mrows},{"mistral:fixture-customer"})
        tmp.cleanup()
    def test_collect_omits_mistral_when_unbound(self):
        tmp,doc=self._run_collect({})
        self.assertFalse([r for r in doc["observations"] if r["provider"]=="mistral"])
        tmp.cleanup()

if __name__=="__main__": unittest.main()
