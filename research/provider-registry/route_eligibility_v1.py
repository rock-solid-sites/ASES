"""Conservative route evidence classification, never spend authorization."""
from decimal import Decimal, InvalidOperation

POSITIVE = {'observed_headroom'}
NEGATIVE = {'exhausted', 'blocked', 'account_mismatch'}

def classify(provider, usage, launcher, model):
    """Separate funding and launcher evidence; no model becomes admissible."""
    state = usage.get('state', 'unknown')
    account = usage.get('account')
    funding = 'unknown'
    if state in NEGATIVE:
        funding = 'unavailable'
    elif provider.startswith('cerebras'):
        if state == 'usage_only' and isinstance(account, dict):
            # A successful cached inference proves access at observation time,
            # not current credit or a durable allowance.
            funding = 'inference_observed_balance_unknown' if account.get('inference_available') is True else 'unavailable' if account.get('http_status') == 402 else 'unknown'
    elif state in POSITIVE:
        if provider == 'deepseek':
            balances = usage.get('balances') or []
            try:
                positive = any(Decimal(x['total_balance']) > 0 for x in balances)
            except (KeyError, ValueError, InvalidOperation, TypeError):
                positive = False
            funding = 'positive_reported_balance' if positive else 'unknown'
        elif provider in ('vercel', 'openrouter'):
            balance = usage.get('credit_balance') or {}
            try:
                funding = 'positive_reported_balance' if Decimal(balance['remaining']) > 0 else 'unknown'
            except (KeyError, ValueError, InvalidOperation, TypeError):
                pass
        else:
            funding = 'observed_headroom_unverified_for_model'
    elif state == 'usage_only':
        funding = 'usage_observed_balance_unknown'
    has_launcher = bool(model.get('launchers'))
    return {'funding_evidence': funding,
            'launcher_evidence': 'catalogued' if has_launcher else 'not_catalogued',
            'route_candidate': has_launcher and funding in ('positive_reported_balance', 'observed_headroom_unverified_for_model'),
            'model_entitlement_verified': False,
            'invocation_qualified': False,
            'admission_authority': False}
