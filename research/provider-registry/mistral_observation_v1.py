"""Read-only Mistral Vibe subscription allowance observation (WNASES-65 / ASES-38).

Contract source: the installed Vibe CLI source, not guesswork:
- vibe.setup.auth.whoami.WhoAmIResult         GET https://console.mistral.ai/api/vibe/whoami
- vibe.app_server._billing.SubscriptionResult GET https://api.mistral.ai/v1/billing/subscription
- vibe.app_server._billing.BudgetResult       GET https://api.mistral.ai/v1/billing/budget

This module performs no network I/O and handles no credentials. The HTTP
transport is injected by the authorized caller as
``transport(url) -> (http_status_or_None, json_payload_or_None)``; wiring an
authenticated live transport is deliberately not part of this slice.

Semantics:
- used/remaining/overage derive only from provider-reported initial_budget and
  usage_percentage. Nothing is hardcoded and no Vibe local cost is consulted.
- initial_budget <= 0 reads as unknown (the CLI likewise hides non-positive
  budgets), never as zero capacity.
- currency is not modeled by the installed CLI (extra fields are ignored); it
  is accepted when present (the 2026-12-13 qualified payload carried USD) and
  reads as unknown when absent. It is never assumed.
- payg_enabled combines the budget flag with the subscription fallback,
  mirroring the CLI _budget_view composition; unknown stays unknown, and
  conflicting budget/subscription flags or conflicting plan names also read
  as unknown rather than last-read-wins.
- Only the Vibe Code allowance (vibe_budget) is observed. The API principal's
  api_budget is a distinct principal and is intentionally not merged.
- Observation rows carry admission_authority=False; nothing here authorizes
  launch, reservation or spending.
"""
import math
import urllib.parse

from capacity_observation_v1 import iso, number
from live_observation_v0 import observation

CONSOLE_BASE = "https://console.mistral.ai"
API_BASE = "https://api.mistral.ai"
WHOAMI_PATH = "/api/vibe/whoami"
SUBSCRIPTION_PATH = "/v1/billing/subscription"
BUDGET_PATH = "/v1/billing/budget"
ALLOWED_HOSTS = {"console.mistral.ai", "api.mistral.ai"}
PLAN_KINDS = {"api", "chat", "mistral_code"}  # AccountPlanKind
UNVERIFIED_ACCOUNT = "mistral:unverified"


def _qualified(base):
    p = urllib.parse.urlsplit(base + "/")
    return p.scheme == "https" and p.netloc in ALLOWED_HOSTS


def parse_whoami(v):
    if not isinstance(v, dict): return None
    kind = v.get("plan_type")
    if not isinstance(kind, str): return None
    kind = kind.strip().lower()
    if kind not in PLAN_KINDS: return None
    name = v.get("plan_name")
    if not isinstance(name, str) or not name.strip(): return None
    customer = v.get("customer_id")
    if customer is not None and (not isinstance(customer, str) or not customer.strip()): return None
    paid = v.get("has_paid_vibe_entitlement")
    if paid is not None and type(paid) is not bool: return None
    return {"plan_type": kind, "plan_name": name.strip(),
            "customer_id": customer.strip() if isinstance(customer, str) else None,
            "has_paid_vibe_entitlement": paid}


def parse_subscription(v):
    if not isinstance(v, dict): return None
    name = v.get("plan_name")
    if not isinstance(name, str) or not name.strip(): return None
    payg = v.get("vibe_payg_enabled")
    if payg is not None and type(payg) is not bool: return None
    return {"plan_name": name.strip(), "vibe_payg_enabled": payg}


def parse_budget(v):
    """Vibe Code allowance only; api_budget (API principal) is never merged."""
    if not isinstance(v, dict): return None
    detail = v.get("vibe_budget")
    if not isinstance(detail, dict): return None
    pct = detail.get("usage_percentage")
    initial = detail.get("initial_budget")
    if not number(pct) or not number(initial) or pct < 0 or initial <= 0: return None
    used = initial * pct / 100
    if not math.isfinite(used): return None
    raw_reset = detail.get("reset_at")
    if raw_reset is None: reset = None
    else:
        reset = iso(raw_reset)
        if reset is None: return None
    payg = detail.get("payg_enabled")
    if payg is not None and type(payg) is not bool: return None
    currency = detail.get("currency")
    if currency is not None and (not isinstance(currency, str) or not currency.strip()): return None
    return {"usage_percentage": pct, "initial": initial, "used": used,
            "remaining": max(0.0, initial - used), "overage": max(0.0, used - initial),
            "currency": currency.strip() if isinstance(currency, str) else None,
            "reset_at": reset, "payg_enabled": payg}


def mistral_probe(transport, console_base=CONSOLE_BASE, api_base=API_BASE, now=None):
    """Emit identity/subscription/allowance rows via an injected transport.

    transport(url) -> (status_or_None, payload_or_None). Only the qualified
    HTTPS origins and exact paths are requested; anything else is refused.
    """
    if not _qualified(console_base) or not _qualified(api_base):
        raise ValueError("unapproved origin")
    rows = []
    identity = None
    url = console_base + WHOAMI_PATH
    code, payload = transport(url)
    if code == 200: identity = parse_whoami(payload)
    account = "mistral:" + identity["customer_id"] if identity and identity["customer_id"] else UNVERIFIED_ACCOUNT
    rows.append(observation("mistral", account, "identity", url, code, identity, now))
    subscription = None
    url = api_base + SUBSCRIPTION_PATH
    code, payload = transport(url)
    if code == 200: subscription = parse_subscription(payload)
    rows.append(observation("mistral", account, "subscription", url, code, subscription, now))
    url = api_base + BUDGET_PATH
    code, payload = transport(url)
    budget = parse_budget(payload) if code == 200 else None
    data = None
    if budget is not None:
        payg = budget["payg_enabled"]
        sub_payg = subscription["vibe_payg_enabled"] if subscription is not None else None
        if payg is not None and sub_payg is not None and payg != sub_payg:
            payg = None  # conflicting provider fields read as unknown, never last-read-wins
        elif payg is None:
            payg = sub_payg  # budget flag absent: subscription fallback, mirroring CLI _budget_view
        who_plan = identity["plan_name"] if identity else None
        sub_plan = subscription["plan_name"] if subscription is not None else None
        if who_plan and sub_plan and who_plan.strip().upper() != sub_plan.strip().upper():
            plan = None  # conflicting plan names read as unknown
        else:
            plan = sub_plan or who_plan  # billing plan name preferred, mirroring the CLI
        data = {**budget, "payg_enabled": payg, "plan": plan,
                "principal": identity["plan_type"] if identity else None, "account": account}
    rows.append(observation("mistral", account, "allowance", url, code, data, now))
    return rows
