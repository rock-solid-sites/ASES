import datetime as dt
import tempfile
import unittest
from pathlib import Path
from capacity_observation_v1 import parse_go, parse_grove, parse_codex, parse_meminfo, local_capacity, usable_meter
UTC=dt.timezone.utc
NOW=dt.datetime(2026,12,8,8,tzinfo=UTC)
FUTURE="2026-12-08T12:00:00Z"

class CapacityTests(unittest.TestCase):
    def go(self,p=20):
        return {"usage":{w:{"status":"ok","percent":p,"resetsAt":FUTURE} for w in ("rolling","weekly","monthly")}}
    def test_go_remaining_by_independent_window(self):
        out=parse_go(self.go())
        self.assertEqual([x["remaining_percent"] for x in out],[80,80,80])
        self.assertEqual(len({x["meter"] for x in out}),3)
        self.assertTrue(all(x["unit"]=="percent_of_window" for x in out))
    def test_go_missing_invalid_and_bool_are_unknown(self):
        for p in (None,True,101,-1,"40"):
            self.assertIsNone(parse_go(self.go(p)))
        self.assertIsNone(parse_go({"usage":{}}))
        v=self.go();del v["usage"]["rolling"]["resetsAt"];self.assertIsNone(parse_go(v))
    def test_go_exhausted_and_conflict(self):
        v=self.go(100)
        for w in v["usage"].values():w["status"]="rate-limited"
        self.assertEqual(parse_go(v)[0]["remaining_percent"],0)
        v["usage"]["rolling"]["percent"]=99
        self.assertIsNone(parse_go(v))
    def test_grove_separate_floor_and_bank(self):
        v={"meter":{"window":{"percent_left":20,"resets_at":FUTURE},"week":{"percent_left":40,"resets_at":FUTURE},"month":{"percent_left":50,"renews_at":FUTURE},"flash":{"percent_left":90,"pacing":True,"next_at":FUTURE,"full_at":FUTURE},"bank":{"days":2,"cap_days":10},"available_now_percent_of_window":20,"walled":False}}
        out=parse_grove(v)
        self.assertEqual({x["meter"]:x["remaining_percent"] for x in out["windows"]},{"window":20,"week":40,"month":50,"flash":90})
        self.assertEqual(out["bank"]["days"],2)
        self.assertTrue(out["windows"][-1]["pacing"])
    def test_grove_missing_not_zero(self):
        self.assertIsNone(parse_grove({"meter":{"week":{"percent_left":True}}}))
        self.assertIsNone(parse_grove({"meter":{}}))
        out=parse_grove({"meter":{"week":{"percent_left":0,"resets_at":FUTURE}}})
        self.assertEqual(out["windows"][0]["remaining_percent"],0)
        self.assertEqual(len(out["windows"]),1)
    def test_codex_buckets_and_distinct_resets(self):
        v={"accountId":"synthetic","ordinaryUsageAllowed":True,"rateLimits":{"limitId":"codex","planType":"plus","primary":{"usedPercent":12,"windowDurationMins":300,"resetsAt":int(NOW.timestamp())+3600},"secondary":{"usedPercent":99,"windowDurationMins":10080,"resetsAt":int(NOW.timestamp())+86400}}}
        out=parse_codex(v)
        self.assertEqual(out["account"],"codex:synthetic")
        self.assertEqual([x["remaining_percent"] for x in out["windows"]],[88,1])
        self.assertEqual([x["duration_minutes"] for x in out["windows"]],[300,10080])
    def test_codex_malformed_window_and_identity(self):
        self.assertIsNone(parse_codex({"rateLimits":{"primary":{"usedPercent":12}}}))
        self.assertIsNone(parse_codex({"accountId":"synthetic","rateLimits":{"limitId":"codex","primary":{"usedPercent":-1,"windowDurationMins":300,"resetsAt":1}}}))
    def test_codex_does_not_double_count_alias(self):
        w={"limitId":"codex","primary":{"usedPercent":20,"windowDurationMins":300,"resetsAt":int(NOW.timestamp())+3600}}
        v={"accountId":"a","rateLimits":w,"rateLimitsByLimitId":{"codex":w}}
        self.assertEqual(len(parse_codex(v)["windows"]),1)
    def test_memavailable_not_memfree(self):
        m=parse_meminfo("MemTotal: 1000 kB\nMemFree: 100 kB\nMemAvailable: 600 kB\n")
        self.assertEqual(m,{"total_bytes":1024000,"available_bytes":614400})
        self.assertIsNone(parse_meminfo("MemTotal: 1000 kB\nMemFree: 100 kB\n"))
        self.assertIsNone(parse_meminfo("MemTotal: 1000 kB\nMemAvailable: 1200 kB\n"))
    def test_guest_metrics_are_not_reservations(self):
        out=local_capacity()
        self.assertGreater(out["memory"]["total_bytes"],0)
        self.assertLessEqual(out["disk"]["available_bytes"],out["disk"]["total_bytes"])
        self.assertGreater(out["cpu"]["logical_count"],0)
        self.assertFalse(out["admission_authority"])
    def test_stale_or_reset_meter_is_not_usable(self):
        meter=parse_go(self.go())[0]
        self.assertTrue(usable_meter(meter,NOW,NOW+dt.timedelta(minutes=1),600))
        self.assertFalse(usable_meter(meter,NOW,NOW+dt.timedelta(minutes=10),600))
        self.assertFalse(usable_meter(meter,NOW,NOW-dt.timedelta(seconds=1),600))
        self.assertFalse(usable_meter(meter,NOW,dt.datetime(2026,12,8,12,tzinfo=UTC),99999))
    def test_conflicting_or_unknown_reset_is_not_usable(self):
        meter={"remaining_percent":10,"resets_at":None}
        self.assertFalse(usable_meter(meter,NOW,NOW,600))
        meter={"remaining_percent":0,"resets_at":FUTURE}
        self.assertFalse(usable_meter(meter,NOW,NOW,600))
