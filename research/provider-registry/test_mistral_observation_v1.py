import datetime as dt
import unittest
from mistral_observation_v1 import (parse_whoami, parse_subscription, parse_budget,
                                    mistral_probe, UNVERIFIED_ACCOUNT, WHOAMI_PATH,
                                    SUBSCRIPTION_PATH, BUDGET_PATH, CONSOLE_BASE, API_BASE)
from live_observation_v0 import fresh

UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 13, 10, tzinfo=UTC)
RESET = "2027-01-01T00:00:00Z"
WHOAMI_URL = CONSOLE_BASE + WHOAMI_PATH
SUB_URL = API_BASE + SUBSCRIPTION_PATH
BUDGET_URL = API_BASE + BUDGET_PATH


def whoami_payload(**over):
    v = {"plan_type": "chat", "plan_name": "FREE", "customer_id": "fixture-customer",
         "has_paid_vibe_entitlement": False, "api_base": API_BASE, "vibe_base": "https://chat.mistral.ai"}
    v.update(over)
    return v


def subscription_payload(**over):
    v = {"plan_name": "FREE", "vibe_payg_enabled": False}
    v.update(over)
    return v


def budget_payload(**over):
    detail = {"usage_percentage": 0.0, "initial_budget": 10.0, "currency": "USD",
              "reset_at": RESET, "payg_enabled": False}
    detail.update(over.pop("detail", {}))
    v = {"vibe_budget": detail}
    v.update(over)
    return v


SECRET_REF = "00000000-0000-0000-0000-000000000000"
FIXTURE_RESPONSES = {
    WHOAMI_URL: (200, whoami_payload()),
    SUB_URL: (200, subscription_payload()),
    BUDGET_URL: (200, budget_payload()),
}


class FixtureTransport:
    def __init__(self, mapping):
        self.mapping = mapping
        self.calls = []

    def __call__(self, url):
        self.calls.append(url)
        return self.mapping.get(url, (None, None))


class ParserTests(unittest.TestCase):
    def test_whoami_contract(self):
        out = parse_whoami(whoami_payload())
        self.assertEqual(out, {"plan_type": "chat", "plan_name": "FREE",
                               "customer_id": "fixture-customer", "has_paid_vibe_entitlement": False})
        self.assertEqual(parse_whoami(whoami_payload(plan_type=" Chat "))["plan_type"], "chat")
        for bad in (whoami_payload(plan_type="enterprise"), whoami_payload(plan_name=""),
                    whoami_payload(customer_id=123), whoami_payload(customer_id=""),
                    whoami_payload(has_paid_vibe_entitlement="yes"), {"plan_name": "FREE"}):
            self.assertIsNone(parse_whoami(bad))
        self.assertIsNone(parse_whoami(None))

    def test_subscription_contract(self):
        self.assertEqual(parse_subscription(subscription_payload()),
                         {"plan_name": "FREE", "vibe_payg_enabled": False})
        self.assertEqual(parse_subscription(subscription_payload(vibe_payg_enabled=None)),
                         {"plan_name": "FREE", "vibe_payg_enabled": None})
        for bad in (subscription_payload(plan_name=""), subscription_payload(vibe_payg_enabled="yes"),
                    {"vibe_payg_enabled": False}):
            self.assertIsNone(parse_subscription(bad))

    def test_budget_derives_amounts(self):
        out = parse_budget(budget_payload())
        self.assertEqual(out["initial"], 10.0)
        self.assertEqual(out["used"], 0.0)
        self.assertEqual(out["remaining"], 10.0)
        self.assertEqual(out["overage"], 0.0)
        self.assertEqual(out["currency"], "USD")
        self.assertEqual(out["reset_at"], "2027-01-01T00:00:00+00:00")
        self.assertFalse(out["payg_enabled"])
        out = parse_budget(budget_payload(detail={"usage_percentage": 42.5, "initial_budget": 150.0}))
        self.assertAlmostEqual(out["used"], 63.75)
        self.assertAlmostEqual(out["remaining"], 86.25)
        out = parse_budget(budget_payload(detail={"usage_percentage": 100.0}))
        self.assertEqual(out["remaining"], 0.0)
        out = parse_budget(budget_payload(detail={"usage_percentage": 120.0}))
        self.assertEqual(out["used"], 12.0)
        self.assertEqual(out["remaining"], 0.0)
        self.assertEqual(out["overage"], 2.0)

    def test_budget_unknown_is_not_zero(self):
        self.assertIsNone(parse_budget({}))
        self.assertIsNone(parse_budget({"api_budget": {"usage_percentage": 5.0, "initial_budget": 100.0}}))
        both = parse_budget(budget_payload(api_budget={"usage_percentage": 5.0, "initial_budget": 100.0}))
        self.assertNotIn("api_budget", both)
        self.assertEqual(both["initial"], 10.0)
        for bad in (budget_payload(detail={"initial_budget": 0.0}),
                    budget_payload(detail={"initial_budget": -5.0}),
                    budget_payload(detail={"usage_percentage": -1.0}),
                    budget_payload(detail={"usage_percentage": True}),
                    budget_payload(detail={"reset_at": "not-a-date"}),
                    budget_payload(detail={"payg_enabled": "yes"}),
                    budget_payload(detail={"currency": 123}),
                    budget_payload(detail={"usage_percentage": 1e308, "initial_budget": 1e308})):
            self.assertIsNone(parse_budget(bad))
        out = parse_budget(budget_payload(detail={"reset_at": None, "currency": None, "payg_enabled": None}))
        self.assertIsNone(out["reset_at"])
        self.assertIsNone(out["currency"])
        self.assertIsNone(out["payg_enabled"])


class ProbeTests(unittest.TestCase):
    def test_rows_account_and_no_authority(self):
        t = FixtureTransport({WHOAMI_URL: (200, whoami_payload()),
                              SUB_URL: (200, subscription_payload()),
                              BUDGET_URL: (200, budget_payload())})
        rows = mistral_probe(t, now=NOW)
        self.assertEqual([r["kind"] for r in rows], ["identity", "subscription", "allowance"])
        self.assertEqual({r["account"] for r in rows}, {"mistral:fixture-customer"})
        self.assertTrue(all(r["status"] == "observed" for r in rows))
        self.assertTrue(all(r["admission_authority"] is False and r["remaining"] is None for r in rows))
        self.assertEqual(t.calls, [WHOAMI_URL, SUB_URL, BUDGET_URL])
        data = rows[2]["data"]
        self.assertEqual(data["account"], "mistral:fixture-customer")
        self.assertEqual(data["initial"], 10.0)
        self.assertEqual(data["used"], 0.0)
        self.assertEqual(data["remaining"], 10.0)
        self.assertEqual(data["overage"], 0.0)
        self.assertEqual(data["currency"], "USD")
        self.assertEqual(data["plan"], "FREE")
        self.assertEqual(data["principal"], "chat")
        self.assertFalse(data["payg_enabled"])
        self.assertTrue(fresh(rows[2], NOW + dt.timedelta(seconds=1), 300))

    def test_payg_fallback_and_plan_preference(self):
        t = FixtureTransport({WHOAMI_URL: (200, whoami_payload(plan_name="FREE")),
                              SUB_URL: (200, subscription_payload(plan_name="FREE", vibe_payg_enabled=True)),
                              BUDGET_URL: (200, budget_payload(detail={"payg_enabled": None}))})
        rows = mistral_probe(t, now=NOW)
        data = rows[2]["data"]
        self.assertTrue(data["payg_enabled"])  # subscription fallback, mirroring CLI _budget_view
        self.assertEqual(data["plan"], "FREE")  # consistent names: billing name preferred
        t = FixtureTransport({WHOAMI_URL: (200, whoami_payload(plan_name="Free")),
                              SUB_URL: (200, subscription_payload(plan_name="FREE")),
                              BUDGET_URL: (200, budget_payload())})
        self.assertEqual(mistral_probe(t, now=NOW)[2]["data"]["plan"], "FREE")  # case-insensitive match

    def test_conflicting_fields_read_as_unknown(self):
        t = FixtureTransport({WHOAMI_URL: (200, whoami_payload(plan_name="FREE")),
                              SUB_URL: (200, subscription_payload(plan_name="PRO", vibe_payg_enabled=False)),
                              BUDGET_URL: (200, budget_payload(detail={"payg_enabled": True}))})
        data = mistral_probe(t, now=NOW)[2]["data"]
        self.assertIsNone(data["payg_enabled"])  # budget True vs subscription False: unknown
        self.assertIsNone(data["plan"])  # whoami FREE vs subscription PRO: unknown

    def test_plan_fallback_to_whoami_when_subscription_denied(self):
        t = FixtureTransport({WHOAMI_URL: (200, whoami_payload(plan_name="FREE")),
                              SUB_URL: (403, None),
                              BUDGET_URL: (200, budget_payload())})
        rows = mistral_probe(t, now=NOW)
        self.assertEqual(rows[1]["status"], "forbidden")
        self.assertEqual(rows[2]["data"]["plan"], "FREE")

    def test_identity_failure_leaves_account_unverified(self):
        t = FixtureTransport({WHOAMI_URL: (403, None),
                              SUB_URL: (200, subscription_payload()),
                              BUDGET_URL: (200, budget_payload())})
        rows = mistral_probe(t, now=NOW)
        self.assertEqual(rows[0]["status"], "forbidden")
        self.assertEqual({r["account"] for r in rows}, {UNVERIFIED_ACCOUNT})
        self.assertEqual(rows[2]["status"], "observed")
        self.assertIsNone(rows[2]["data"]["principal"])

    def test_error_classification(self):
        t = FixtureTransport({WHOAMI_URL: (200, whoami_payload()),
                              SUB_URL: (200, subscription_payload()),
                              BUDGET_URL: (403, None)})
        rows = mistral_probe(t, now=NOW)
        self.assertEqual(rows[2]["status"], "forbidden")
        self.assertIsNone(rows[2]["data"])
        t = FixtureTransport({WHOAMI_URL: (200, whoami_payload()),
                              SUB_URL: (200, subscription_payload()),
                              BUDGET_URL: (200, {"unexpected": "shape"})})
        rows = mistral_probe(t, now=NOW)
        self.assertEqual(rows[2]["status"], "invalid_response")
        t = FixtureTransport({})
        rows = mistral_probe(t, now=NOW)
        self.assertTrue(all(r["status"] == "unavailable" for r in rows))

    def test_origin_guard(self):
        t = FixtureTransport({})
        for base in ("https://evil.example", "https://console.mistral.ai.evil.com",
                     "http://console.mistral.ai", "https://api.mistral.ai@evil.com"):
            with self.assertRaises(ValueError):
                mistral_probe(t, console_base=base)
            with self.assertRaises(ValueError):
                mistral_probe(t, api_base=base)


if __name__ == "__main__":
    unittest.main()
