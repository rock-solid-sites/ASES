"""Local read-only console usage overview. Cached by default, explicit refresh.

Lists provider balances and usage at a glance from the private snapshot store.
The cached path never calls providers; --refresh uses the existing scoped
refresh mechanism (bindings, secret retrieval, collection lock, snapshots).
Not a scheduler, admission gate or spending authority: every entry carries
admission_authority=False and reservable=False. Unknown is not zero; a stale
or failed refresh is never shown as current success; currencies and accounts
are never aggregated.
"""
import argparse
import datetime as dt
import json
from pathlib import Path

from availability_query_v1 import (KNOWN, REFRESHABLE, evaluate, latest_rows,
                                   refresh_provider, result)

UTC = dt.timezone.utc
GOOD_STATES = {"observed_headroom", "usage_only", "exhausted", "blocked"}


def _entry(provider, rows, ref, now):
    value = evaluate(provider, rows, now)
    value["snapshot"] = ref
    if rows and "observed_at" not in value:
        times = [r["observed_at"] for r in rows
                 if isinstance(r, dict) and isinstance(r.get("observed_at"), str)]
        if times:
            value["observed_at"] = max(times)
    return value


def build_overview(root, bindings, providers=None, refresh=False, now=None, secret_fn=None, get_fn=None):
    """Per-provider usage entries from cached snapshots, with optional refresh.

    providers: explicit scope (a single provider) or None for the full cached
    overview. refresh: refresh providers first (all refreshable providers when
    providers is None). A failed or unqualified refresh yields an error entry;
    cached data is never presented as current success after a failed refresh,
    and one provider's failure does not fail the whole overview. secret_fn and
    get_fn are injectable for local tests, mirroring refresh_provider.
    """
    entries = {}
    refreshed = {}
    refresh_targets = []
    if refresh:
        refresh_targets = list(providers) if providers else sorted(REFRESHABLE)
    for provider in refresh_targets:
        if provider not in REFRESHABLE and provider!="groq":
            entries[provider] = {**result(provider, "refresh_not_qualified"),
                                 "refresh_error": "not_refreshable"}
            continue
        try:
            rows, ref = refresh_provider(root, bindings, provider, secret_fn=secret_fn, get_fn=get_fn)
            refreshed[provider] = (rows, ref)
        except Exception as e:  # partial results; record type only, never messages
            entries[provider] = {**result(provider, "refresh_failed"),
                                 "refresh_error": type(e).__name__}
    # Capture evaluation time after refresh so freshly observed rows are not
    # future-dated relative to it (mirroring availability_query_v1.main).
    now = now or dt.datetime.now(UTC)
    for provider, (rows, ref) in refreshed.items():
        entries[provider] = _entry(provider, rows, ref, now)
        entries[provider]["refresh"] = "ok" if entries[provider]["state"] in GOOD_STATES else "failed"
    scan = list(providers) if providers else sorted(KNOWN)
    for provider in scan:
        if provider in entries:
            continue
        try:
            rows, ref = latest_rows(root, provider)
        except Exception as e:
            entries[provider] = {**result(provider, "invalid"), "snapshot_error": type(e).__name__}
            continue
        if not rows:
            if providers:  # explicitly requested but nothing cached
                entries[provider] = {**result(provider, "unknown"), "snapshot": ref,
                                     "note": "no cached observation"}
            continue
        entries[provider] = _entry(provider, rows, ref, now)
    return [entries[p] for p in sorted(entries)]


def format_human(entries):
    if not entries:
        return "no cached observations; run with --refresh --provider <name> to observe a provider"
    lines = []
    for e in entries:
        lines.append("%s: %s" % (e["provider"], e["state"]))
        if e.get("account"):
            if e.get("account_bound"):
                bound = "bound"
            elif e["account"].endswith("credential-scoped"):
                bound = "credential-scoped, not a verified identity"
            else:
                bound = "not bound in this query"
            lines.append("  account: %s (%s)" % (e["account"], bound))
        if "allowance" in e:
            a = e["allowance"]
            parts = ["%s=%s" % (k, a[k]) for k in
                     ("initial", "used", "remaining", "overage", "usage_percentage") if k in a]
            lines.append("  allowance: " + " ".join(parts) +
                         " currency=%s reset_at=%s plan=%s principal=%s payg_enabled=%s overage_possible=%s" % (
                             e.get("currency"), e.get("reset_at"), e.get("plan"),
                             e.get("principal"), e.get("payg_enabled"), e.get("overage_possible")))
            if e.get("reset_unknown"):
                lines.append("  reset unknown: allowance period unverifiable")
        if "workers_ai_daily" in e:
            a=e["workers_ai_daily"]
            lines.append("  Workers AI: reported_neurons=%s estimated_free_remaining=%s daily_free_neurons=%s reset_at=%s" % (a["reported_neurons"],a["estimated_remaining_neurons"],a["daily_free_neurons"],a["reset_at"]))
            lines.append("  analytics_row_present=%s reported_requests=%s billing_plan=free (operator confirmed); analytics may lag; not a spending limit" % (a["analytics_row_present"],a["reported_requests"]))
        if e["provider"] in ("vaaya","axforge") and e.get("inference_model"):
            lines.append("  verified_model=%s enumerated_models=%s balance=unknown" % (e["inference_model"],e.get("model_count")))
        if e["provider"]=="cerebras":
            for a in e.get("accounts",[]):
                lines.append("  %s: inference_available=%s HTTP=%s balance_usd=unknown" % (a["account"],a["inference_available"],a["http_status"]))
                if a.get("rate_limits"):
                    lines.append("    rate limits: " + " ".join("%s=%s" % (k,v) for k,v in sorted(a["rate_limits"].items())))
        if "groq_rate_limits" in e:
            g=e["groq_rate_limits"]; v=g["limits"]
            lines.append("  model=%s requests=%s/%s tokens=%s/%s reset_requests=%s reset_tokens=%s request_tokens=%s" % (g["model"],v["remaining-requests"],v["limit-requests"],v["remaining-tokens"],v["limit-tokens"],v["reset-requests"],v["reset-tokens"],g["request_tokens"]))
        if "credit_balance" in e:
            b=e["credit_balance"]; lines.append("  balance %s: remaining=%s used=%s" % (b["currency"],b["remaining"],b["used"]))
        for b in e.get("balances", []):
            lines.append("  balance %s: total=%s granted=%s topped_up=%s (reported by provider)" % (
                b["currency"], b["total_balance"], b["granted_balance"], b["topped_up_balance"]))
        if "is_available" in e:
            lines.append("  is_available=%s" % e["is_available"])
            if e.get("balance_available") is False:
                lines.append("  provider reports balance not available for use (reason not documented)")
        for w in e.get("windows", []):
            lines.append("  window %s: remaining=%s%% resets_at=%s" % (
                w["meter"], w["remaining_percent"], w["resets_at"]))
        if "guest" in e:
            lines.append("  guest: " + json.dumps(e["guest"], sort_keys=True))
        if e.get("kinds"):
            denied = (" denied=" + str(e["denied_kinds"])) if e.get("denied_kinds") else ""
            lines.append("  usage kinds: %s%s" % (e["kinds"], denied))
        meta = ["%s=%s" % (k, e[k]) for k in ("observed_at", "age_seconds", "ttl_seconds", "snapshot")
                if e.get(k) is not None]
        if meta:
            lines.append("  " + " ".join(meta))
        if e.get("refresh_error"):
            lines.append("  refresh failed: %s (cached data not shown as current)" % e["refresh_error"])
        if e.get("snapshot_error"):
            lines.append("  snapshot read failed: %s" % e["snapshot_error"])
        if e.get("note"):
            lines.append("  note: %s" % e["note"])
        lines.append("  admission_authority=%s reservable=%s" % (
            e.get("admission_authority"), e.get("reservable")))
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--state-dir", type=Path, required=True)
    p.add_argument("--bindings", type=Path, required=True)
    p.add_argument("--provider", choices=sorted(KNOWN), help="Scope to one provider")
    p.add_argument("--refresh", action="store_true",
                   help="Explicitly refresh first (all refreshable providers, or --provider); "
                        "cached reads never call providers")
    p.add_argument("--json", action="store_true", help="Machine-readable JSON output")
    a = p.parse_args(argv)
    entries = build_overview(a.state_dir, a.bindings,
                             providers=[a.provider] if a.provider else None, refresh=a.refresh)
    if a.json:
        print(json.dumps({"providers": entries, "admission_authority": False}, sort_keys=True))
    else:
        print(format_human(entries))
    return 0 if entries and all(e["state"] in GOOD_STATES for e in entries) else 2


if __name__ == "__main__":
    raise SystemExit(main())
