import datetime as dt
import json
import os
from pathlib import Path
import tempfile
import unittest
from availability_query_v1 import evaluate, latest_rows, refresh_provider
from live_observation_v0 import save_snapshot, collection_lock

UTC=dt.timezone.utc
NOW=dt.datetime(2026,12,8,10,tzinfo=UTC)
ACCOUNT="codex:fixture-account"
def iso(t):return t.isoformat()
def codex(age=0, remaining=60, reset=3600, account=ACCOUNT, status="observed", allowed=True, control=False):
    return {"provider":"codex","account":account,"kind":"quota_windows","status":status,
            "observed_at":iso(NOW-dt.timedelta(seconds=age)),
            "data":{"account":account,"ordinary_usage_allowed":allowed,"spend_control_reached":control,
             "windows":[{"meter":"codex:primary","unit":"percent_of_window","remaining_percent":remaining,"resets_at":iso(NOW+dt.timedelta(seconds=reset))},
                        {"meter":"codex:secondary","unit":"percent_of_window","remaining_percent":90,"resets_at":iso(NOW+dt.timedelta(days=2))}]},
             "admission_authority":False,"remaining":None}
def guest(age=0,avail=100):
    return {"provider":"vps","account":"configured-guest","kind":"guest_capacity","status":"observed","observed_at":iso(NOW-dt.timedelta(seconds=age)),
       "data":{"memory":{"total_bytes":200,"available_bytes":avail},"disk":{"total_bytes":2000,"available_bytes":1000},"cpu":{"logical_count":2,"load_1_5_15":[0.1,0.2,0.3]}}}
class QueryTests(unittest.TestCase):
    def test_fresh_is_observation_not_authority(self):
        x=evaluate("codex",[codex()],NOW,ACCOUNT)
        self.assertEqual(x["state"],"observed_headroom")
        self.assertFalse(x["admission_authority"])
        self.assertFalse(x["reservable"])
        self.assertEqual(x["windows"][0]["remaining_percent"],60)
    def test_stale_future_and_reset(self):
        self.assertEqual(evaluate("codex",[codex(age=120)],NOW,ACCOUNT)["state"],"stale")
        self.assertEqual(evaluate("codex",[codex(age=-1)],NOW,ACCOUNT)["state"],"invalid")
        self.assertEqual(evaluate("codex",[codex(reset=0)],NOW,ACCOUNT)["state"],"stale")
    def test_exhausted_and_blocked(self):
        self.assertEqual(evaluate("codex",[codex(remaining=0)],NOW,ACCOUNT)["state"],"exhausted")
        self.assertEqual(evaluate("codex",[codex(allowed=False)],NOW,ACCOUNT)["state"],"blocked")
        self.assertEqual(evaluate("codex",[codex(control=True)],NOW,ACCOUNT)["state"],"blocked")
        self.assertEqual(evaluate("codex",[codex(allowed=None)],NOW,ACCOUNT)["state"],"unknown")
    def test_binding_and_duplicate(self):
        self.assertEqual(evaluate("codex",[codex()],NOW,"codex:other")["state"],"account_mismatch")
        self.assertEqual(evaluate("codex",[codex(),codex(account="codex:other")],NOW,None)["state"],"ambiguous")
        self.assertEqual(evaluate("codex",[codex(),codex(remaining=0)],NOW,ACCOUNT)["state"],"invalid")
        self.assertFalse(evaluate("codex",[codex()],NOW,None)["account_bound"])
    def test_malformed_meter_not_fresh(self):
        for v in (None,True,101,-1):
            self.assertEqual(evaluate("codex",[codex(remaining=v)],NOW,ACCOUNT)["state"],"invalid")
        v=codex();v["data"]["account"]="different"
        self.assertEqual(evaluate("codex",[v],NOW,ACCOUNT)["state"],"invalid")
        v=codex();v["data"]["windows"].append(v["data"]["windows"][0])
        self.assertEqual(evaluate("codex",[v],NOW,ACCOUNT)["state"],"invalid")
    def test_error_supersedes_account_mismatch(self):
        x=codex(status="unavailable",account="unverified-local-account");x["data"]=None
        self.assertEqual(evaluate("codex",[x],NOW,ACCOUNT)["state"],"unavailable")
    def test_guest_freshness_and_no_reservation(self):
        x=evaluate("vps",[guest()],NOW,"configured-guest")
        self.assertEqual(x["state"],"observed_headroom")
        self.assertFalse(x["reservable"])
        self.assertEqual(x["guest"]["memory"]["available_bytes"],100)
        self.assertEqual(evaluate("vps",[guest(age=15)],NOW,None)["state"],"stale")
        self.assertEqual(evaluate("vps",[guest(avail=201)],NOW,None)["state"],"invalid")
    def test_billing_is_not_capacity(self):
        x=codex();x.update(provider="github",kind="billing_summary",data={"remaining":100},account="github:a")
        result=evaluate("github",[x],NOW,"github:a")
        self.assertEqual(result["state"],"usage_only")
        self.assertFalse(result["reservable"])
        self.assertEqual(evaluate("phoenix-grove",[],NOW,None)["state"],"unknown")
    def test_scoped_snapshot_does_not_erase_other_provider(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); a=save_snapshot(p,{"version":0,"observations":[codex(),guest()]})
            b=save_snapshot(p,{"version":0,"scope":["vps"],"observations":[guest(avail=50)]})
            rows,ref=latest_rows(p,"codex")
            self.assertEqual(rows,[codex()]);self.assertEqual(ref,a.name)
            rows,ref=latest_rows(p,"vps");self.assertEqual(rows,[guest(avail=50)])
    def test_new_failure_and_corrupt_snapshot_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);a=save_snapshot(p,{"version":0,"observations":[codex()]})
            b=save_snapshot(p,{"version":0,"scope":["codex"],"observations":[codex(status="unavailable")]})
            self.assertEqual(latest_rows(p,"codex")[0][0]["status"],"unavailable")
            b.write_text("{")
            with self.assertRaises(ValueError):latest_rows(p,"codex")
    def test_older_file_mtime_cannot_override_publication_order(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);a=save_snapshot(p,{"version":0,"observations":[codex(remaining=100)]})
            b=save_snapshot(p,{"version":0,"scope":["codex"],"observations":[codex(remaining=0)]})
            os.utime(a,ns=(b.stat().st_mtime_ns+1000000000,b.stat().st_mtime_ns+1000000000))
            self.assertEqual(latest_rows(p,"codex")[0][0]["data"]["windows"][0]["remaining_percent"],0)
    def test_scope_omission_never_falls_back(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);a=save_snapshot(p,{"version":0,"observations":[codex()]})
            b=save_snapshot(p,{"version":0,"scope":["codex"],"observations":[]})
            self.assertEqual(latest_rows(p,"codex")[0],[])
    def test_unqualified_refresh_has_no_provider_calls(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):refresh_provider(Path(d),Path(d)/"bindings.json","phoenix-grove")
    def test_collection_lock_contention_and_release(self):
        import subprocess,sys
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            cmd=[sys.executable,"-c","from live_observation_v0 import collection_lock; from pathlib import Path; import sys; p=Path(sys.argv[1]);\nwith collection_lock(p,timeout=.1): print('acquired')",d]
            with collection_lock(p):
                blocked=subprocess.run(cmd,capture_output=True,timeout=3)
                self.assertNotEqual(blocked.returncode,0)
                self.assertIn(b"TimeoutError",blocked.stderr)
            available=subprocess.run(cmd,capture_output=True,timeout=3)
            self.assertEqual(available.returncode,0)
            self.assertIn(b"acquired",available.stdout)
    def test_codex_opt_in_required(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);b=p/"bindings.json";b.write_text('{"version":0}');b.chmod(0o600)
            with self.assertRaises(PermissionError):refresh_provider(p,b,"codex")
