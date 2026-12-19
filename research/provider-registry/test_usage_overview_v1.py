import datetime as dt
import io
import json
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import availability_query_v1 as aq
import live_observation_v0 as lo
import usage_overview_v1 as ov
from availability_query_v1 import evaluate, latest_rows, refresh_provider
from live_observation_v0 import observation, save_snapshot
from deepseek_observation_v1 import CREDENTIAL_SCOPED_ACCOUNT
from test_mistral_observation_v1 import FIXTURE_RESPONSES as MISTRAL_RESPONSES
from test_deepseek_observation_v1 import FIXTURE_RESPONSES as DS_RESPONSES, BALANCE_URL as DS_URL

UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 19, 10, tzinfo=UTC)
MISTRAL_ACCOUNT = "mistral:fixture-customer"
MISTRAL_SECRET_REF = "mistral-ref-1"
DEEPSEEK_SECRET_REF = "deepseek-ref-1"


def iso(t):
    return t.isoformat()


def mistral_allowance(now, age=0, initial=10.0, used=0.0, reset="2027-01-01T00:00:00+00:00"):
    remaining = max(0.0, initial - used)
    overage = max(0.0, used - initial)
    pct = used / initial * 100 if initial > 0 else 0.0
    return {"provider": "mistral", "account": MISTRAL_ACCOUNT, "kind": "allowance", "status": "observed",
            "observed_at": iso(now - dt.timedelta(seconds=age)), "http_status": 200,
            "data": {"account": MISTRAL_ACCOUNT, "initial": initial, "used": used,
                     "remaining": remaining, "overage": overage, "usage_percentage": pct,
                     "currency": "USD", "reset_at": reset, "payg_enabled": False,
                     "plan": "FREE", "principal": "chat"},
            "admission_authority": False, "remaining": None}


def guest_row(now, age=0, avail=100):
    return {"provider": "vps", "account": "configured-guest", "kind": "guest_capacity", "status": "observed",
            "observed_at": iso(now - dt.timedelta(seconds=age)), "http_status": None,
            "data": {"memory": {"total_bytes": 200, "available_bytes": avail},
                     "disk": {"total_bytes": 2000, "available_bytes": 1000},
                     "cpu": {"logical_count": 2, "load_1_5_15": [0.1, 0.2, 0.3]}},
            "admission_authority": False, "remaining": None}


def ds_balance(now, age=0, available=True, balances=None, status="observed",
               account=CREDENTIAL_SCOPED_ACCOUNT, data_account=None):
    if balances is None:
        balances = [{"currency": "CNY", "total_balance": "110.00", "granted_balance": "10.00",
                     "topped_up_balance": "100.00"}]
    data = None
    if status == "observed":
        data = {"is_available": available, "balances": balances,
                "account": data_account or account}
    return {"provider": "deepseek", "account": account, "kind": "balance", "status": status,
            "observed_at": iso(now - dt.timedelta(seconds=age)),
            "http_status": 200 if status == "observed" else None,
            "data": data, "admission_authority": False, "remaining": None}


ZERO_BALANCES = [{"currency": "CNY", "total_balance": "0.00", "granted_balance": "0.00",
                  "topped_up_balance": "0.00"}]
MIXED_BALANCES = [
    {"currency": "CNY", "total_balance": "0.00", "granted_balance": "0.00", "topped_up_balance": "0.00"},
    {"currency": "USD", "total_balance": "5.50", "granted_balance": "0.00", "topped_up_balance": "5.50"}]


class DeepSeekEvaluateTests(unittest.TestCase):
    def test_headroom_reported_balances(self):
        x = evaluate("deepseek", [ds_balance(NOW)], NOW, None)
        self.assertEqual(x["state"], "observed_headroom")
        self.assertEqual(x["account"], CREDENTIAL_SCOPED_ACCOUNT)
        self.assertFalse(x["account_bound"])  # credential-scoped label is never a verified identity
        self.assertFalse(x["reservable"])
        self.assertFalse(x["admission_authority"])
        self.assertTrue(x["is_available"])
        self.assertEqual(x["balances"], [{"currency": "CNY", "total_balance": "110.00",
                                          "granted_balance": "10.00", "topped_up_balance": "100.00"}])
        self.assertEqual(x["ttl_seconds"], 300)
        self.assertNotIn("reset_at", x)  # no reset is invented

    def test_zero_balance_is_exhausted_not_unknown(self):
        x = evaluate("deepseek", [ds_balance(NOW, balances=ZERO_BALANCES)], NOW, None)
        self.assertEqual(x["state"], "exhausted")
        self.assertEqual(x["balances"][0]["total_balance"], "0.00")  # reported zero preserved

    def test_multiple_currencies_not_aggregated(self):
        x = evaluate("deepseek", [ds_balance(NOW, balances=MIXED_BALANCES)], NOW, None)
        self.assertEqual(x["state"], "observed_headroom")
        self.assertEqual([b["currency"] for b in x["balances"]], ["CNY", "USD"])
        self.assertEqual(x["balances"][0]["total_balance"], "0.00")
        self.assertEqual(x["balances"][1]["total_balance"], "5.50")

    def test_is_available_false_reads_unknown(self):
        x = evaluate("deepseek", [ds_balance(NOW, available=False)], NOW, None)
        self.assertEqual(x["state"], "unknown")
        self.assertFalse(x["balance_available"])
        self.assertFalse(x["is_available"])
        self.assertEqual(len(x["balances"]), 1)  # reported balances still shown

    def test_stale_and_future(self):
        self.assertEqual(evaluate("deepseek", [ds_balance(NOW, age=300)], NOW, None)["state"], "stale")
        self.assertEqual(evaluate("deepseek", [ds_balance(NOW, age=299)], NOW, None)["state"], "observed_headroom")
        self.assertEqual(evaluate("deepseek", [ds_balance(NOW, age=-1)], NOW, None)["state"], "invalid")

    def test_malformed_data_invalid(self):
        good = {"currency": "CNY", "total_balance": "110.00", "granted_balance": "10.00",
                "topped_up_balance": "100.00"}
        for bad in (ds_balance(NOW, data_account="deepseek:other"),
                    ds_balance(NOW, available="yes"),
                    ds_balance(NOW, balances=[]),
                    ds_balance(NOW, balances=["CNY"]),
                    ds_balance(NOW, balances=[{**good, "currency": ""}]),
                    ds_balance(NOW, balances=[good, good]),
                    ds_balance(NOW, balances=[{**good, "total_balance": 110.0}]),
                    ds_balance(NOW, balances=[{**good, "total_balance": "-1.00"}]),
                    ds_balance(NOW, balances=[{**good, "total_balance": "NaN"}])):
            self.assertEqual(evaluate("deepseek", [bad], NOW, None)["state"], "invalid", bad)
        for mutate in (lambda r: r["data"].update(balances=None),
                       lambda r: r["data"].update(balances="not-a-list"),
                       lambda r: r["data"].update(is_available=None)):
            row = ds_balance(NOW)
            mutate(row)
            self.assertEqual(evaluate("deepseek", [row], NOW, None)["state"], "invalid")

    def test_failure_status_propagates(self):
        row = ds_balance(NOW, status="forbidden")
        self.assertEqual(evaluate("deepseek", [row], NOW, None)["state"], "forbidden")
        row = ds_balance(NOW, status="unavailable")
        self.assertEqual(evaluate("deepseek", [row], NOW, None)["state"], "unavailable")

    def test_account_mismatch_and_never_bound(self):
        self.assertEqual(evaluate("deepseek", [ds_balance(NOW)], NOW, "deepseek:other")["state"],
                         "account_mismatch")
        x = evaluate("deepseek", [ds_balance(NOW)], NOW, CREDENTIAL_SCOPED_ACCOUNT)
        self.assertEqual(x["state"], "observed_headroom")
        self.assertFalse(x["account_bound"])

    def test_ambiguous_accounts(self):
        rows = [ds_balance(NOW), ds_balance(NOW, account="deepseek:other", data_account="deepseek:other")]
        self.assertEqual(evaluate("deepseek", rows, NOW, None)["state"], "ambiguous")


class DeepSeekRefreshTests(unittest.TestCase):
    def bindings(self, p, cfg=None):
        b = p / "bindings.json"
        b.write_text(json.dumps(cfg if cfg is not None else
                                {"version": 0, "deepseek": DEEPSEEK_SECRET_REF}))
        b.chmod(0o600)
        return b

    def test_refresh_wired_through_observer_transport(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            calls = []
            def fake_secret(ref):
                self.assertEqual(ref, DEEPSEEK_SECRET_REF)
                return "ds-fixture-token"
            def fake_get(url, token):
                calls.append((url, token))
                if not token:
                    return (None, None)
                return DS_RESPONSES.get(url, (None, None))
            rows, ref = refresh_provider(root, b, "deepseek", secret_fn=fake_secret, get_fn=fake_get)
            self.assertEqual([r["kind"] for r in rows], ["balance"])
            self.assertTrue(all(r["status"] == "observed" for r in rows))
            self.assertEqual({r["account"] for r in rows}, {CREDENTIAL_SCOPED_ACCOUNT})
            self.assertEqual(calls, [(DS_URL, "ds-fixture-token")])
            rows2, ref2 = latest_rows(root, "deepseek")
            self.assertEqual(ref, ref2)
            x = evaluate("deepseek", rows2, dt.datetime.now(UTC), None)
            self.assertEqual(x["state"], "observed_headroom")
            self.assertEqual(x["balances"][0]["total_balance"], "110.00")
            self.assertFalse(x["reservable"])
            self.assertFalse(x["admission_authority"])

    def test_refresh_requires_binding_and_secret(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"
            b = self.bindings(p, {"version": 0})
            with self.assertRaises(PermissionError):
                refresh_provider(root, b, "deepseek", secret_fn=lambda r: "t", get_fn=lambda u, t: (None, None))
            b = self.bindings(p)
            with self.assertRaises(PermissionError):
                refresh_provider(root, b, "deepseek", secret_fn=lambda r: None, get_fn=lambda u, t: (None, None))

    def test_refresh_bindings_permissions_and_version(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            b.chmod(0o644)
            with self.assertRaises(PermissionError):
                refresh_provider(root, b, "deepseek", secret_fn=lambda r: "t", get_fn=lambda u, t: (None, None))
            b = self.bindings(p, {"version": 1, "deepseek": DEEPSEEK_SECRET_REF})
            with self.assertRaises(ValueError):
                refresh_provider(root, b, "deepseek", secret_fn=lambda r: "t", get_fn=lambda u, t: (None, None))

    def test_scoped_refresh_supersedes_without_touching_others(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            save_snapshot(root, {"version": 0, "observations": [mistral_allowance(NOW), guest_row(NOW), ds_balance(NOW)]})
            refresh_provider(root, b, "deepseek", secret_fn=lambda r: "t",
                             get_fn=lambda u, t: DS_RESPONSES.get(u, (None, None)))
            rows, _ = latest_rows(root, "deepseek")
            self.assertEqual(evaluate("deepseek", rows, dt.datetime.now(UTC), None)["state"], "observed_headroom")
            rows, _ = latest_rows(root, "mistral")
            self.assertEqual(rows, [mistral_allowance(NOW)])
            rows, _ = latest_rows(root, "vps")
            self.assertEqual(rows, [guest_row(NOW)])


class DeepSeekCollectTests(unittest.TestCase):
    def _run_collect(self, extra_cfg):
        tmp = tempfile.TemporaryDirectory()
        p = Path(tmp.name); root = p / "obs"
        inv = p / "inv.json"; inv.write_text(json.dumps({"records": []}))
        cfg = {"version": 0, "inventory_metadata": {"vault_entries": 0, "provider_counts": {}, "observed_at": None}}
        cfg.update(extra_cfg)
        b = p / "bindings.json"; b.write_text(json.dumps(cfg)); b.chmod(0o600)
        responses = {**MISTRAL_RESPONSES, **DS_RESPONSES}
        def fake_get(url, token):
            if not token:
                return (None, None)
            return responses.get(url, (None, None))
        with mock.patch.object(lo, "fetch_secret", lambda ref: "fixture-token" if ref else None), \
             mock.patch.object(lo, "get", fake_get):
            lo.collect(root, inv, b)
        snap = max(root.glob("*.json"), key=lambda x: x.name)
        return tmp, json.loads(snap.read_text())

    def test_collect_includes_deepseek_and_mistral_when_bound(self):
        tmp, doc = self._run_collect({"mistral": MISTRAL_SECRET_REF, "deepseek": DEEPSEEK_SECRET_REF})
        dsrows = [r for r in doc["observations"] if r["provider"] == "deepseek"]
        self.assertEqual(len(dsrows), 1)
        self.assertEqual(dsrows[0]["kind"], "balance")
        self.assertEqual(dsrows[0]["status"], "observed")
        self.assertEqual(dsrows[0]["account"], CREDENTIAL_SCOPED_ACCOUNT)
        mrows = [r for r in doc["observations"] if r["provider"] == "mistral"]
        self.assertEqual({r["kind"] for r in mrows}, {"identity", "subscription", "allowance"})
        tmp.cleanup()

    def test_collect_omits_deepseek_when_unbound(self):
        tmp, doc = self._run_collect({"mistral": MISTRAL_SECRET_REF})
        self.assertFalse([r for r in doc["observations"] if r["provider"] == "deepseek"])
        tmp.cleanup()


class OverviewTests(unittest.TestCase):
    def bindings(self, p, cfg=None):
        b = p / "bindings.json"
        b.write_text(json.dumps(cfg if cfg is not None else
                                {"version": 0, "mistral": MISTRAL_SECRET_REF,
                                 "deepseek": DEEPSEEK_SECRET_REF}))
        b.chmod(0o600)
        return b

    def fake_secret(self, ref):
        return {MISTRAL_SECRET_REF: "m-token", DEEPSEEK_SECRET_REF: "ds-token"}.get(ref)

    def fake_get(self, url, token):
        if not token:
            return (None, None)
        return {**MISTRAL_RESPONSES, **DS_RESPONSES}.get(url, (None, None))

    def test_cached_overview_mixed_providers_no_provider_calls(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            save_snapshot(root, {"version": 0, "observations":
                                 [mistral_allowance(NOW), ds_balance(NOW), guest_row(NOW)]})
            with mock.patch.object(ov, "refresh_provider", side_effect=AssertionError("must not refresh")), \
                 mock.patch.object(aq, "get", side_effect=AssertionError("must not call providers")), \
                 mock.patch.object(lo, "get", side_effect=AssertionError("must not call providers")):
                entries = ov.build_overview(root, b, now=NOW)
            by = {e["provider"]: e for e in entries}
            self.assertEqual(set(by), {"mistral", "deepseek", "vps"})
            self.assertEqual(by["mistral"]["state"], "observed_headroom")
            self.assertEqual(by["mistral"]["allowance"]["remaining"], 10.0)
            self.assertEqual(by["deepseek"]["state"], "observed_headroom")
            self.assertEqual(by["deepseek"]["balances"][0]["currency"], "CNY")
            self.assertEqual(by["vps"]["state"], "observed_headroom")
            for e in entries:
                self.assertFalse(e["admission_authority"])
                self.assertFalse(e["reservable"])
                self.assertIn("snapshot", e)

    def test_cached_scoped_provider(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            save_snapshot(root, {"version": 0, "observations": [mistral_allowance(NOW), ds_balance(NOW)]})
            entries = ov.build_overview(root, b, providers=["deepseek"], now=NOW)
            self.assertEqual([e["provider"] for e in entries], ["deepseek"])

    def test_requested_provider_without_data_is_unknown(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            entries = ov.build_overview(root, b, providers=["deepseek"], now=NOW)
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["state"], "unknown")
            self.assertEqual(entries[0]["note"], "no cached observation")

    def test_scoped_refresh(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            real_now = dt.datetime.now(UTC)  # refresh stamps rows at real now
            save_snapshot(root, {"version": 0, "observations":
                                 [mistral_allowance(real_now), ds_balance(real_now, age=9999)]})
            entries = ov.build_overview(root, b, providers=["deepseek"], refresh=True,
                                        secret_fn=self.fake_secret, get_fn=self.fake_get)
            self.assertEqual([e["provider"] for e in entries], ["deepseek"])
            self.assertEqual(entries[0]["state"], "observed_headroom")
            self.assertEqual(entries[0]["refresh"], "ok")
            rows, _ = latest_rows(root, "mistral")
            self.assertEqual(rows, [mistral_allowance(real_now)])  # scoped refresh leaves others untouched

    def test_refresh_all_partial_results(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p, {"version": 0, "monitor_codex_local": False,
                                                                 "mistral": MISTRAL_SECRET_REF,
                                                                 "deepseek": DEEPSEEK_SECRET_REF})
            entries = ov.build_overview(root, b, refresh=True,
                                        secret_fn=self.fake_secret, get_fn=self.fake_get)
            by = {e["provider"]: e for e in entries}
            self.assertEqual(by["codex"]["state"], "refresh_failed")  # no local opt-in
            self.assertEqual(by["codex"]["refresh_error"], "PermissionError")
            self.assertEqual(by["vps"]["state"], "observed_headroom")
            self.assertEqual(by["mistral"]["state"], "observed_headroom")
            self.assertEqual(by["deepseek"]["state"], "observed_headroom")

    def test_failed_refresh_is_not_current_success(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"
            b = self.bindings(p, {"version": 0})  # no deepseek binding
            save_snapshot(root, {"version": 0, "observations": [ds_balance(NOW)]})
            entries = ov.build_overview(root, b, providers=["deepseek"], refresh=True, now=NOW,
                                        secret_fn=self.fake_secret, get_fn=self.fake_get)
            self.assertEqual(len(entries), 1)
            e = entries[0]
            self.assertEqual(e["state"], "refresh_failed")
            self.assertEqual(e["refresh_error"], "PermissionError")
            self.assertNotIn("balances", e)  # cached data not shown as current
            # The old snapshot remains on disk; a later cached read shows its age honestly.
            rows, _ = latest_rows(root, "deepseek")
            self.assertEqual(len(rows), 1)

    def test_refresh_not_qualified_provider(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            entries = ov.build_overview(root, b, providers=["github"], refresh=True, now=NOW)
            self.assertEqual(entries[0]["state"], "refresh_not_qualified")

    def test_main_json_output_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"
            real_now = dt.datetime.now(UTC)
            save_snapshot(root, {"version": 0, "observations":
                                 [mistral_allowance(real_now), ds_balance(real_now), guest_row(real_now)]})
            b = self.bindings(p)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = ov.main(["--state-dir", str(root), "--bindings", str(b), "--json"])
            self.assertEqual(code, 0)
            doc = json.loads(buf.getvalue())
            self.assertFalse(doc["admission_authority"])
            by = {e["provider"]: e for e in doc["providers"]}
            self.assertEqual(by["mistral"]["state"], "observed_headroom")
            self.assertEqual(by["deepseek"]["state"], "observed_headroom")
            self.assertEqual(by["vps"]["state"], "observed_headroom")
            for e in doc["providers"]:
                self.assertFalse(e["admission_authority"])
                self.assertFalse(e["reservable"])

    def test_main_human_output(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"
            real_now = dt.datetime.now(UTC)
            save_snapshot(root, {"version": 0, "observations": [ds_balance(real_now)]})
            b = self.bindings(p)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = ov.main(["--state-dir", str(root), "--bindings", str(b)])
            self.assertEqual(code, 0)
            out = buf.getvalue()
            self.assertIn("deepseek: observed_headroom", out)
            self.assertIn("balance CNY: total=110.00 granted=10.00 topped_up=100.00 (reported by provider)", out)
            self.assertIn("credential-scoped", out)
            self.assertIn("admission_authority=False", out)

    def test_main_exit_2_when_not_all_good(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"
            real_now = dt.datetime.now(UTC)
            save_snapshot(root, {"version": 0, "observations": [ds_balance(real_now, available=False)]})
            b = self.bindings(p)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = ov.main(["--state-dir", str(root), "--bindings", str(b), "--json"])
            self.assertEqual(code, 2)
            doc = json.loads(buf.getvalue())
            self.assertEqual(doc["providers"][0]["state"], "unknown")

    def test_empty_overview_hint_and_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = ov.main(["--state-dir", str(root), "--bindings", str(b)])
            self.assertEqual(code, 2)
            self.assertIn("no cached observations", buf.getvalue())
            self.assertIn("--refresh --provider", buf.getvalue())

    def test_no_secret_leakage(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); root = p / "obs"; b = self.bindings(p)
            entries = ov.build_overview(root, b, refresh=True, now=NOW,
                                        secret_fn=self.fake_secret, get_fn=self.fake_get)
            text = ov.format_human(entries) + json.dumps(entries)
            for secret in ("m-token", "ds-token", MISTRAL_SECRET_REF, DEEPSEEK_SECRET_REF):
                self.assertNotIn(secret, text)

    def test_next_provider_needs_only_adapter_and_registration(self):
        # Demonstrates the recipe: a third provider works through one adapter
        # module plus one PROBE_ADAPTERS registry entry — no edits to
        # collection, refresh, locking, snapshot persistence or the overview.
        fake_module = types.ModuleType("fake_observation_v1")
        def fake_probe(transport, now=None):
            url = "https://api.fake.example/balance"
            code, payload = transport(url)
            data = {"account": "fake:credential-scoped"} if code == 200 else None
            return [observation("fake", "fake:credential-scoped", "balance", url, code, data, now)]
        fake_module.fake_probe = fake_probe
        sys.modules["fake_observation_v1"] = fake_module
        lo.PROBE_ADAPTERS["fake"] = ("fake_observation_v1", "fake_probe")
        try:
            with tempfile.TemporaryDirectory() as d:
                p = Path(d); root = p / "obs"
                b = p / "bindings.json"
                b.write_text(json.dumps({"version": 0, "fake": DEEPSEEK_SECRET_REF})); b.chmod(0o600)
                calls = []
                def fake_get(url, token):
                    calls.append((url, token))
                    return (200, {"anything": True}) if token else (None, None)
                rows, ref = refresh_provider(root, b, "fake", secret_fn=lambda r: "fake-token",
                                             get_fn=fake_get)
                self.assertEqual(rows[0]["provider"], "fake")
                self.assertEqual(calls, [("https://api.fake.example/balance", "fake-token")])
                rows2, _ = latest_rows(root, "fake")
                self.assertEqual(rows2[0]["status"], "observed")
                # Usage-only evaluation works without a new evaluate branch.
                x = evaluate("fake", rows2, dt.datetime.now(UTC), None)
                self.assertEqual(x["state"], "usage_only")
                self.assertEqual(x["kinds"], ["balance"])
        finally:
            del lo.PROBE_ADAPTERS["fake"]
            del sys.modules["fake_observation_v1"]


if __name__ == "__main__":
    unittest.main()
