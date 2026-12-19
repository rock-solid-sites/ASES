"""Read-only DeepSeek account balance observation (usage-console-20261219).

Contract source: official DeepSeek API documentation
https://api-docs.deepseek.com/api/get-user-balance (verified 2026-12-19):
- GET https://api.deepseek.com/user/balance with ``Authorization: Bearer <key>``
- Response: ``is_available`` (bool) and ``balance_infos`` — a non-empty array of
  ``currency`` plus decimal strings ``total_balance``, ``granted_balance`` and
  ``topped_up_balance``.

This module performs no network I/O and handles no credentials. The HTTP
transport is injected by the authorized caller as
``transport(url) -> (http_status_or_None, json_payload_or_None)``; wiring an
authenticated live transport is deliberately not part of this slice.

Semantics:
- Reported decimal strings are preserved verbatim in observation data. They are
  provider-reported values, not estimates, and are never summed across
  currencies or accounts.
- The balance endpoint returns no account identity. The account label is
  therefore ``deepseek:credential-scoped``: it scopes the credential, it is not
  a verified account identity, and evaluation never marks it bound.
- No reset time, initial limit, used amount, account identity or overage status
  is invented; the API does not report them.
- ``is_available=false`` is a reported flag without documented further
  semantics; evaluation reads it as unknown, never as zero or exhausted.
- Observation rows carry admission_authority=False; nothing here authorizes
  launch, reservation or spending. No inference calls are made.
"""
import urllib.parse
from decimal import Decimal, InvalidOperation

from live_observation_v0 import observation

API_BASE = "https://api.deepseek.com"
BALANCE_PATH = "/user/balance"
ALLOWED_HOSTS = {"api.deepseek.com"}
CREDENTIAL_SCOPED_ACCOUNT = "deepseek:credential-scoped"
BALANCE_FIELDS = ("total_balance", "granted_balance", "topped_up_balance")


def _qualified(base):
    p = urllib.parse.urlsplit(base + "/")
    return p.scheme == "https" and p.netloc in ALLOWED_HOSTS


def _decimal(value):
    """Validate a reported non-negative finite decimal string; else None."""
    if not isinstance(value, str):
        return None
    try:
        d = Decimal(value)
    except InvalidOperation:
        return None
    if not d.is_finite() or d < 0:
        return None
    return d


def parse_balance(v):
    """Validate the documented /user/balance payload; fail closed.

    Returns {"is_available": bool, "balances": [{currency, total_balance,
    granted_balance, topped_up_balance}]} with the reported decimal strings
    preserved, or None when the payload does not match the contract.
    """
    if not isinstance(v, dict):
        return None
    available = v.get("is_available")
    if type(available) is not bool:
        return None
    infos = v.get("balance_infos")
    if not isinstance(infos, list) or not infos:
        return None
    balances = []
    seen = set()
    for info in infos:
        if not isinstance(info, dict):
            return None
        currency = info.get("currency")
        if not isinstance(currency, str) or not currency.strip():
            return None
        currency = currency.strip()
        if currency in seen:  # duplicate currencies would be ambiguous
            return None
        seen.add(currency)
        entry = {"currency": currency}
        for field in BALANCE_FIELDS:
            raw = info.get(field)
            if _decimal(raw) is None:
                return None
            entry[field] = raw  # reported string preserved verbatim
        balances.append(entry)
    return {"is_available": available, "balances": balances}


def deepseek_probe(transport, api_base=API_BASE, now=None):
    """Emit the credential-scoped balance row via an injected transport.

    transport(url) -> (status_or_None, payload_or_None). Only the qualified
    HTTPS origin and exact path are requested; anything else is refused.
    """
    if not _qualified(api_base):
        raise ValueError("unapproved origin")
    url = api_base + BALANCE_PATH
    code, payload = transport(url)
    data = parse_balance(payload) if code == 200 else None
    if data is not None:
        data["account"] = CREDENTIAL_SCOPED_ACCOUNT
    return [observation("deepseek", CREDENTIAL_SCOPED_ACCOUNT, "balance", url, code, data, now)]
