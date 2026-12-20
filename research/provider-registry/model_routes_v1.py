"""Read-only discovery/usage join. Never equates model listing with admission.

Each view refreshes model discovery live (falling back to the last cache with
error and last_updated on failure) and refreshes provider usage evidence when
an adapter exists. Non-refreshable or failed usage observations keep their
last update time and report the update error.
"""
import argparse
import datetime as dt
import json
from pathlib import Path

from model_discovery_v1 import discover, PROVIDERS
from usage_overview_v1 import build_overview
from availability_query_v1 import KNOWN, REFRESHABLE
from launcher_evidence_v1 import opencode_catalogue, annotate
from route_eligibility_v1 import classify

STATE = Path('/root/.local/state/ases/resource-solver/observations')
BINDINGS = Path('/root/.config/ases/resource-solver/bindings.json')


def _now_iso():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def highest_time(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return max(a, b)


def _last_observed_time(provider, root):
    """Latest recorded observation timestamp for a provider, even if a later
    unrelated full snapshot superseded it in the availability view."""
    latest = None
    try:
        for path in sorted(root.glob('*.json'), reverse=True):
            if path.is_symlink() or path.stat().st_mode & 0o077:
                continue
            try:
                doc = json.loads(path.read_text())
            except (OSError, ValueError):
                continue
            for row in doc.get('observations', []) if isinstance(doc, dict) else []:
                if isinstance(row, dict) and row.get('provider') == provider:
                    stamp = row.get('observed_at')
                    if isinstance(stamp, str) and (latest is None or stamp > latest):
                        latest = stamp
    except (OSError, ValueError):
        return latest
    return latest


def _usage_evidence(provider, overview_fn, state, bindings, now, refresh=True):
    attempted = _now_iso()
    if provider in KNOWN:
        cached_entries = overview_fn(state, bindings, providers=[provider], refresh=False, now=now)
        cached = cached_entries[0] if cached_entries else {'provider': provider, 'state': 'unknown'}
    else:
        cached = {'provider': provider, 'state': 'unknown', 'account': None,
                  'account_bound': False, 'admission_authority': False,
                  'reservable': False, 'note': 'provider not in usage observer'}
    last = cached.get('observed_at') or _last_observed_time(provider, state)
    update = {'attempted_at': attempted, 'refreshed_at': None, 'ok': False,
              'error': None, 'last_updated': last, 'source': 'cache'}
    if provider not in KNOWN:
        update['error'] = 'no_usage_adapter'
        return cached, update
    if not refresh:
        update['error'] = 'refresh_disabled'
        return cached, update
    if provider not in REFRESHABLE:
        update['error'] = 'refresh_not_supported'
        result = dict(cached)
        if result.get('state') != 'unknown':
            result['last_known_state'] = result.get('state')
            result['state'] = 'refresh_unavailable'
        return result, update
    try:
        fresh_entries = overview_fn(state, bindings, providers=[provider], refresh=True, now=now)
        fresh = fresh_entries[0] if fresh_entries else None
    except Exception as exc:
        update['error'] = type(exc).__name__
        result = dict(cached)
        if result.get('state') != 'unknown':
            result['last_known_state'] = result.get('state')
            result['state'] = 'refresh_failed'
        return result, update
    error = None
    if fresh is None:
        error = 'refresh_produced_no_entry'
    elif fresh.get('refresh_error'):
        error = str(fresh.get('refresh_error'))
    elif fresh.get('state') in ('refresh_failed', 'refresh_unavailable', 'invalid', 'stale'):
        error = fresh.get('state')
    if error:
        update['error'] = error
        update['last_updated'] = highest_time(last, fresh.get('observed_at') if fresh else None)
        result = dict(cached)
        if result.get('state') != 'unknown':
            result['last_known_state'] = result.get('state')
            result['state'] = 'refresh_failed' if error not in ('stale', 'refresh_unavailable') else error
        return result, update
    completed = fresh.get('observed_at') or _now_iso()
    update.update({'refreshed_at': completed, 'ok': True, 'error': None,
                   'last_updated': completed, 'source': 'live'})
    return fresh, update


def routes(provider, discover_fn=discover, overview_fn=build_overview, state=STATE, bindings=BINDINGS, now=None, launcher_fn=opencode_catalogue, kind='text', all_plans=False, refresh=True):
    if provider not in PROVIDERS:
        raise ValueError('unknown provider')
    try:
        catalogue = discover_fn(provider, kind=kind, all_plans=all_plans)
    except TypeError:
        catalogue = discover_fn(provider)
    # A distinct credential may enumerate the same vendor models without sharing credits.
    usage_provider = 'cerebras' if provider == 'cerebras-primary' else provider
    evidence, refresh_meta = _usage_evidence(usage_provider, overview_fn, state, bindings, now, refresh=refresh)
    account = None
    if provider in ('cerebras', 'cerebras-primary'):
        target = 'cerebras:gmail' if provider == 'cerebras' else 'cerebras:primary'
        matches = [x for x in evidence.get('accounts', []) if x.get('account') == target]
        account = matches[0] if len(matches) == 1 else None
    # Launcher discovery is optional evidence; it never confers authority and
    # is not required for a provider/model route to be represented.
    try:
        launcher_models = launcher_fn()
        launcher_state = 'observed'
    except (OSError, ValueError, RuntimeError):
        launcher_models = set()
        launcher_state = 'unavailable'
    matched_models = annotate(provider, catalogue['models'], launcher_models)
    usage_summary = {'state':evidence.get('state','unknown'),'account':account if provider.startswith('cerebras') else evidence.get('account'),'balances':evidence.get('balances'),'credit_balance':evidence.get('credit_balance')}
    for model in matched_models:
        model['eligibility_evidence'] = classify(provider, usage_summary, launcher_state, model)
    # Cache evidence is informative, not a guarantee of current eligibility.
    return {'provider':provider, 'credential_binding':catalogue['credential_binding'],
            'plan_filter': catalogue.get('plan_filter'),
            'filters': catalogue.get('filters', {'kind': kind, 'free_plan_only': not all_plans}),
            'catalogue_count':catalogue['catalogue_count'], 'visible_count':catalogue['count'],
            'catalogue_update': catalogue.get('update'),
            'stale_catalogue': bool(catalogue.get('stale', False)),
            'models':matched_models, 'usage':{
                'state':evidence.get('state','unknown'),
                'observed_at':evidence.get('observed_at'),
                'account':account if provider.startswith('cerebras') else evidence.get('account'),
                'credit_balance':evidence.get('credit_balance'),
                'balances':evidence.get('balances'),
                'windows':evidence.get('windows'),
                'workers_ai_daily':evidence.get('workers_ai_daily'),
                'last_updated':refresh_meta.get('last_updated'),
                'refreshed_at':refresh_meta.get('refreshed_at'),
                'refresh_ok':refresh_meta.get('ok'),
                'refresh_error':refresh_meta.get('error'),
                'last_known_state':evidence.get('last_known_state'),
                'update':refresh_meta},
            'launcher_evidence': launcher_state, 'launcher_required':False,
            'model_route_qualified':False,
            'admission_authority':False, 'reservable':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider',required=True,choices=sorted(PROVIDERS))
    p.add_argument('--kind',choices=('text','coding','decision','embedding','other','all'),default='text')
    p.add_argument('--all-plans',action='store_true')
    p.add_argument('--json',action='store_true')
    a=p.parse_args()
    try:
        data=routes(a.provider,kind=a.kind,all_plans=a.all_plans)
    except Exception as exc:
        print(json.dumps({'provider':a.provider,'status':'route_lookup_failed','error_type':type(exc).__name__,
                          'update':{'ok':False,'error':type(exc).__name__,'last_updated':None}}))
        return 2
    if a.json:
        print(json.dumps(data))
    else:
        usage=data['usage']; cu=data.get('catalogue_update') or {}
        print('%s: %d models shown; usage=%s; launcher=%s; admission=not_qualified' % (
            a.provider,data['visible_count'],usage['state'],data['launcher_evidence']))
        if cu.get('ok'):
            print('model catalogue updated: %s' % cu.get('refreshed_at'))
        else:
            print("model catalogue CAN'T UPDATE: %s; last_updated: %s" % (
                cu.get('error'), cu.get('last_updated') or 'unknown'))
        if usage.get('refresh_ok'):
            print('usage updated: %s' % usage.get('refreshed_at'))
        else:
            print("usage CAN'T UPDATE: %s; last_updated: %s" % (
                usage.get('refresh_error'), usage.get('last_updated') or 'unknown'))
        for model in data['models']:
            print('  '+model['id'])
    return 0

if __name__=='__main__':
    raise SystemExit(main())
