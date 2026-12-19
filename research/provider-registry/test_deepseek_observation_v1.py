import datetime as dt
import unittest
from deepseek_observation_v1 import (parse_balance, deepseek_probe, API_BASE, BALANCE_PATH,
                                     CREDENTIAL_SCOPED_ACCOUNT, BALANCE_FIELDS)
from live_observation_v0 import fresh

UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 19, 10, tzinfo=UTC)
BALANCE_URL = API_BASE + BALANCE_PATH
SECRET_REF = "00000000-0000-0000-0000-000000000000"


def balance_payload(**over):
    v = {"is_available": True, "balance_infos": [
        {"currency": "CNY", "total_balance": "110.00", "granted_balance": "10.00",
         "topped_up_balance": "100.00"}]}
    v.update(over)
    return v


FIXTURE_RESPONSES = {BALANCE_URL: (200, balance_payload())}


class FixtureTransport:
    def __init__(self, mapping):
        self.mapping = mapping
        self.calls = []

    def __call__(self, url):
        self.calls.append(url)
        return self.mapping.get(url, (None, None))


class ParserTests(unittest.TestCase):
    def test_valid_single_currency(self):
        out = parse_balance(balance_payload())
        self.assertEqual(out, {"is_available": True, "balances": [
            {"currency": "CNY", "total_balance": "110.00", "granted_balance": "10.00",
             "topped_up_balance": "100.00"}]})
        # Reported decimal strings preserved verbatim, not converted or estimated.
        self.assertEqual(out["balances"][0]["total_balance"], "110.00")

    def test_zero_is_reported_zero_not_unknown(self):
        out = parse_balance(balance_payload(balance_infos=[
            {"currency": "CNY", "total_balance": "0.00", "granted_balance": "0.00",
             "topped_up_balance": "0.00"}]))
        self.assertIsNotNone(out)
        self.assertEqual(out["balances"][0]["total_balance"], "0.00")

    def test_multiple_currencies_kept_separate(self):
        out = parse_balance(balance_payload(balance_infos=[
            {"currency": "CNY", "total_balance": "110.00", "granted_balance": "10.00",
             "topped_up_balance": "100.00"},
            {"currency": "USD", "total_balance": "5.50", "granted_balance": "0.00",
             "topped_up_balance": "5.50"}]))
        self.assertEqual([b["currency"] for b in out["balances"]], ["CNY", "USD"])
        self.assertEqual(out["balances"][1]["total_balance"], "5.50")

    def test_is_available_false_is_valid_report(self):
        out = parse_balance(balance_payload(is_available=False))
        self.assertIsNotNone(out)
        self.assertFalse(out["is_available"])

    def test_extra_fields_ignored(self):
        out = parse_balance(balance_payload(balance_infos=[
            {"currency": "CNY", "total_balance": "110.00", "granted_balance": "10.00",
             "topped_up_balance": "100.00", "secret": "do not retain"}]))
        self.assertNotIn("secret", out["balances"][0])

    def test_malformed_payloads_rejected(self):
        good = {"currency": "CNY", "total_balance": "110.00", "granted_balance": "10.00",
                "topped_up_balance": "100.00"}
        for bad in (None, {}, {"is_available": True},
                    balance_payload(is_available="yes"),
                    balance_payload(is_available=1),
                    balance_payload(balance_infos=None),
                    balance_payload(balance_infos={}),
                    balance_payload(balance_infos=[]),
                    balance_payload(balance_infos=["CNY"]),
                    balance_payload(balance_infos=[{}]),
                    balance_payload(balance_infos=[{**good, "currency": ""}]),
                    balance_payload(balance_infos=[{**good, "currency": 123}]),
                    balance_payload(balance_infos=[good, good]),  # duplicate currency
                    balance_payload(balance_infos=[{**good, "total_balance": 110.0}]),
                    balance_payload(balance_infos=[{**good, "total_balance": "-1.00"}]),
                    balance_payload(balance_infos=[{**good, "total_balance": "abc"}]),
                    balance_payload(balance_infos=[{**good, "total_balance": "NaN"}]),
                    balance_payload(balance_infos=[{**good, "total_balance": "Infinity"}]),
                    balance_payload(balance_infos=[{**good, "granted_balance": None}])):
            self.assertIsNone(parse_balance(bad), bad)


class ProbeTests(unittest.TestCase):
    def test_row_account_kind_and_no_authority(self):
        t = FixtureTransport(FIXTURE_RESPONSES)
        rows = deepseek_probe(t, now=NOW)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["provider"], "deepseek")
        self.assertEqual(row["kind"], "balance")
        self.assertEqual(row["account"], CREDENTIAL_SCOPED_ACCOUNT)
        self.assertEqual(row["status"], "observed")
        self.assertEqual(row["source"], BALANCE_URL)
        self.assertFalse(row["admission_authority"])
        self.assertIsNone(row["remaining"])
        self.assertEqual(t.calls, [BALANCE_URL])
        self.assertEqual(row["data"]["account"], CREDENTIAL_SCOPED_ACCOUNT)
        self.assertTrue(row["data"]["is_available"])
        self.assertTrue(fresh(row, NOW + dt.timedelta(seconds=1), 300))

    def test_error_classification(self):
        t = FixtureTransport({BALANCE_URL: (403, None)})
        rows = deepseek_probe(t)
        self.assertEqual(rows[0]["status"], "forbidden")
        self.assertIsNone(rows[0]["data"])
        t = FixtureTransport({BALANCE_URL: (200, {"unexpected": "shape"})})
        rows = deepseek_probe(t)
        self.assertEqual(rows[0]["status"], "invalid_response")
        self.assertIsNone(rows[0]["data"])
        t = FixtureTransport({})
        rows = deepseek_probe(t)
        self.assertEqual(rows[0]["status"], "unavailable")
        t = FixtureTransport({BALANCE_URL: (401, None)})
        self.assertEqual(deepseek_probe(t)[0]["status"], "unauthorized")
        t = FixtureTransport({BALANCE_URL: (429, None)})
        self.assertEqual(deepseek_probe(t)[0]["status"], "rate_limited")

    def test_origin_guard(self):
        t = FixtureTransport({})
        for base in ("https://evil.example", "https://api.deepseek.com.evil.com",
                     "http://api.deepseek.com", "https://api.deepseek.com@evil.com"):
            with self.assertRaises(ValueError):
                deepseek_probe(t, api_base=base)


if __name__ == "__main__":
    unittest.main()
