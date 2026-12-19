"""Read-only discovery/usage join. Never equates model listing with admission."""
import argparse
import datetime as dt
import json
from pathlib import Path

from model_discovery_v1 import discover, PROVIDERS
from usage_overview_v1 import build_overview
from launcher_evidence_v1 import opencode_catalogue, annotate
from route_eligibility_v1 import classify

STATE = Path('/root/.local/state/ases/resource-solver/observations')
BINDINGS = Path('/root/.config/ases/resource-solver/bindings.json')

def routes(provider, discover_fn=discover, overview_fn=build_overview, state=STATE, bindings=BINDINGS, now=None, launcher_fn=opencode_catalogue):
    if provider not in PROVIDERS:
        raise ValueError('unknown provider')
    catalogue = discover_fn(provider)
    # A distinct credential may enumerate the same vendor models without sharing credits.
    usage_provider = 'cerebras' if provider == 'cerebras-primary' else provider
    entries = overview_fn(state, bindings, providers=[usage_provider], refresh=False, now=now)
    evidence = entries[0] if entries else {'state':'unknown'}
    account = None
    if provider in ('cerebras', 'cerebras-primary'):
        target = 'cerebras:gmail' if provider == 'cerebras' else 'cerebras:primary'
        matches = [x for x in evidence.get('accounts', []) if x.get('account') == target]
        account = matches[0] if len(matches) == 1 else None
    # Launcher discovery is optional evidence; failures cannot confer authority.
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
            'catalogue_count':catalogue['catalogue_count'], 'visible_count':catalogue['count'],
            'models':matched_models, 'usage':{
                'state':evidence.get('state','unknown'),
                'observed_at':evidence.get('observed_at'),
                'account':account if provider.startswith('cerebras') else evidence.get('account'),
                'credit_balance':evidence.get('credit_balance'),
                'balances':evidence.get('balances'),
                'windows':evidence.get('windows'),
                'workers_ai_daily':evidence.get('workers_ai_daily')},
            'launcher_evidence': launcher_state, 'model_route_qualified':False,
            'admission_authority':False, 'reservable':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider',required=True,choices=sorted(PROVIDERS))
    p.add_argument('--json',action='store_true')
    a=p.parse_args()
    try:
        data=routes(a.provider)
    except Exception as exc:
        print(json.dumps({'provider':a.provider,'status':'route_lookup_failed','error_type':type(exc).__name__}))
        return 2
    if a.json:
        print(json.dumps(data))
    else:
        print('%s: %d models; usage=%s; launcher=%s; admission=not_qualified' % (a.provider,data['visible_count'],data['usage']['state'],data['launcher_evidence']))
        for model in data['models']:
            print('  '+model['id'])
    return 0

if __name__=='__main__':
    raise SystemExit(main())
