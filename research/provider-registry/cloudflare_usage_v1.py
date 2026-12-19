"""Read-only Workers AI daily analytics for the selected account."""
import datetime as dt
from decimal import InvalidOperation
from gateway_balance_v1 import amount
from live_observation_v0 import observation

URL = 'https://api.cloudflare.com/client/v4/graphql'
ACCOUNT_ID = 'bdfa7b03c77a00402ac0fa3541b229be'
QUERY = 'query($a: String!, $d: Date!) { viewer { accounts(filter: {accountTag: $a}) { aiInferenceAdaptiveGroups(limit: 1, filter: {date: $d}) { count sum { totalNeurons } } } } }'
DAILY_FREE_NEURONS = 10000


def query_body(day):
    return {'query': QUERY, 'variables': {'a': ACCOUNT_ID, 'd': day.isoformat()}}


def cloudflare_usage_probe(transport):
    day = dt.datetime.now(dt.timezone.utc).date()
    code, payload = transport(URL, query_body(day))
    data = None
    if code == 200:
        try:
            if payload.get('errors'):
                raise ValueError('GraphQL errors')
            accounts = payload['data']['viewer']['accounts']
            if not isinstance(accounts, list) or len(accounts) != 1:
                raise ValueError('account not returned')
            groups = accounts[0]['aiInferenceAdaptiveGroups']
            if not isinstance(groups, list) or len(groups) > 1:
                raise ValueError('invalid groups')
            used = amount(groups[0]['sum']['totalNeurons']) if groups else amount(0)
            count = groups[0]['count'] if groups else 0
            if used < 0 or type(count) is not int or count < 0:
                raise ValueError('invalid usage')
            reset = dt.datetime.combine(day + dt.timedelta(days=1), dt.time(), tzinfo=dt.timezone.utc)
            data = {'date': day.isoformat(), 'reported_neurons': str(used),
                    'reported_requests': count, 'analytics_row_present': bool(groups),
                    'daily_free_neurons': DAILY_FREE_NEURONS,
                    'estimated_remaining_neurons': str(max(0, DAILY_FREE_NEURONS - used)),
                    'reset_at': reset.isoformat(), 'billing_plan': 'free', 'billing_plan_source': 'operator_confirmed'}
        except (AttributeError, KeyError, TypeError, ValueError, InvalidOperation):
            pass
    return [observation('cloudflare', 'cloudflare:' + ACCOUNT_ID, 'workers_ai_daily', URL, code, data)]
