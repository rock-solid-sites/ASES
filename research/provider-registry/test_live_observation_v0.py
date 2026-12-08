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

if __name__=="__main__": unittest.main()
