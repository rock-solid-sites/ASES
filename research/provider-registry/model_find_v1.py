"""Read-only aggregate model discovery/search across provider-native catalogues.

Default view: free/taster plan models, text/coding only. Decision, embedding,
other, or full-catalogue searches require explicit --kind/--all-plans options.
"""
import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor

from model_discovery_v1 import PROVIDERS, discover

ALL_PROVIDERS = sorted(p for p in PROVIDERS if p != 'cerebras-primary')  # Primary account is known unfunded; explicit diagnostics remain available.


def _norm(value):
    return re.sub(r'[^a-z0-9]+', '', str(value).casefold())


def _match(model, query):
    if not query:
        return True
    q = _norm(query)
    # Match identifiers/names/aliases, not free-form descriptions (which can
    # mention unrelated models as comparisons).
    fields = [model.get('id', ''), model.get('name', ''),
              model.get('task') or '', model.get('type') or '']
    fields.extend(model.get('aliases') or [])
    return any(q in _norm(value) for value in fields)


def find(query='', providers=None, kind='text', all_plans=False):
    selected = list(providers) if providers else list(ALL_PROVIDERS)
    unknown = [p for p in selected if p not in PROVIDERS]
    if unknown:
        raise ValueError('unknown provider(s): ' + ', '.join(unknown))

    def one(provider):
        try:
            found = discover(provider, kind=kind, all_plans=all_plans)
        except Exception as exc:  # keep one provider failure isolated
            return provider, None, {'provider': provider, 'error_type': type(exc).__name__,
                                    'update': {'ok': False, 'error': type(exc).__name__,
                                               'last_updated': None}}
        models = [m for m in found['models'] if _match(m, query)]
        return provider, {
            'provider': provider,
            'count': len(models),
            'catalogue_count': found['catalogue_count'],
            'plan_eligible_count': found['plan_eligible_count'],
            'plan_filter': found.get('plan_filter'),
            'update': found.get('update'),
            'stale': bool(found.get('stale', False)),
            'models': models,
        }, None

    results, errors = [], []
    with ThreadPoolExecutor(max_workers=min(4, len(selected))) as pool:
        for provider, result, error in pool.map(one, selected):
            if error:
                errors.append(error)
            else:
                results.append(result)
    return {
        'query': query,
        'filters': {'kind': kind, 'free_plan_only': not all_plans},
        'results': results,
        'errors': errors,
        'entitlement_verified': False,
        'inference_qualified': False,
        'admission_authority': False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query', nargs='?', default='', help='case-insensitive model id/name/description search')
    parser.add_argument('--provider', action='append', default=None,
                        help='restrict to provider name (may repeat)')
    parser.add_argument('--kind', choices=('text', 'coding', 'decision', 'embedding', 'other', 'all'), default='text')
    parser.add_argument('--all-plans', action='store_true')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        data = find(args.query, args.provider, args.kind, args.all_plans)
    except ValueError as exc:
        print(json.dumps({'status': 'blocked', 'reason': str(exc)}))
        return 2
    if args.json:
        print(json.dumps(data))
    else:
        print('query=%r kind=%s free_plan_only=%s' % (data['query'], data['filters']['kind'], data['filters']['free_plan_only']))
        for result in data['results']:
            print('%s: %d shown of %d catalogue (plan=%s)' % (
                result['provider'], result['count'], result['catalogue_count'],
                (result.get('plan_filter') or {}).get('name')))
            update = result.get('update') or {}
            if update.get('ok'):
                print('  updated: %s (live)' % update.get('refreshed_at'))
            else:
                print("  CAN'T UPDATE: %s; last_updated: %s" % (
                    update.get('error'), update.get('last_updated') or 'unknown'))
            for model in result['models']:
                extra = model.get('task') or model.get('type')
                print('  %s [%s%s]' % (model['id'], model['kind'], ('; ' + extra) if extra else ''))
        for error in data['errors']:
            update = error.get('update') or {}
            print("%s: CAN'T UPDATE: %s; last_updated: %s" % (
                error['provider'], update.get('error', error.get('error_type')),
                update.get('last_updated') or 'unknown'))
    return 0 if not data['errors'] else 2


if __name__ == '__main__':
    sys.exit(main())
