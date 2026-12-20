"""Read-only provider-native model enumeration.

Discovery is not entitlement or admission. By default, providers with a known
personal free/taster plan are filtered to that plan's model subset, and only
text/coding models are returned. Decision, embedding, other, or full-catalogue
queries require an explicit --kind/--all-plans option.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from decimal import Decimal, InvalidOperation
from pathlib import Path

from live_observation_v0 import fetch_secret, NoRedirect

BINDINGS = Path('/root/.config/ases/resource-solver/bindings.json')
from cloudflare_usage_v1 import ACCOUNT_ID as CLOUDFLARE_ACCOUNT

PROVIDERS = {
    'cerebras': ('https://api.cerebras.ai/v1/models', 'cerebras_gmail'),
    'cerebras-primary': ('https://api.cerebras.ai/v1/models', 'cerebras'),
    'cloudflare': ('https://api.cloudflare.com/client/v4/accounts/' + CLOUDFLARE_ACCOUNT + '/ai/models/search', 'cloudflare_workers_ai'),
    'deepseek': ('https://api.deepseek.com/models', 'deepseek'),
    'groq': ('https://api.groq.com/openai/v1/models', 'groq'),
    'axforge': ('https://api.axforge.ai/v1/models', 'axforge'),
    'mistral': ('https://api.mistral.ai/v1/models', 'mistral_api'),
    'phoenix-grove': ('https://api.pgsgrove.com/v1/models', 'phoenix-grove'),
    'openrouter': ('https://openrouter.ai/api/v1/models', 'openrouter'),
    'vercel': ('https://ai-gateway.vercel.sh/v1/models', 'vercel'),
    'vaaya': ('https://vaaya.ai/api/llm/v1/models', 'vaaya'),
    'nvidia': ('https://integrate.api.nvidia.com/v1/models', 'nvidia'),
    'ovhcloud': ('https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/models', None),
}
MISTRAL_MODEL_CATALOG = 'https://api.mistral.ai/v1/model-catalog?surface=vibe-code'
MISTRAL_PLAN_BINDING = 'mistral'
VERCEL_MODELS_PAGE = 'https://vercel.com/ai-gateway/models'
VERCEL_INVENTORY = Path('/opt/ases-resource-solver/observations/reviewer-inventory-20261218.json')
# Observed included Taster chat models in operator/private-review evidence.
# The full 36-model Grove catalogue is not equivalent to Taster entitlement.
PHOENIX_TASTER_INCLUDED = {
    'glm-5.3-flash',
    'deepseek-v4.1-flash-1017',
    'mimo-v2.6-flash',
    'hy4-flash',
}

GROQ_GENERAL_PURPOSE = {'openai/gpt-oss-120b', 'openai/gpt-oss-20b', 'qwen/qwen3.8-27b'}
KINDS = ('text', 'decision', 'embedding', 'other', 'all')
CACHE_ROOT = Path('/root/.local/state/ases/resource-solver/model-discovery-cache')


def _now_iso():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _cache_path(provider, kind, all_plans):
    return CACHE_ROOT / (provider + '.' + kind + '.' + ('all' if all_plans else 'free') + '.json')


def _load_cache(path):
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_mode & 0o077:
            return None
        doc = json.loads(path.read_text())
        if not isinstance(doc, dict) or doc.get('version') != 1 or not isinstance(doc.get('result'), dict):
            return None
        result = dict(doc['result'])
        result['_cached_at'] = doc.get('cached_at')
        return result
    except (OSError, ValueError, TypeError):
        return None


def _save_cache(path, result, cached_at):
    try:
        CACHE_ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
        if CACHE_ROOT.is_symlink() or CACHE_ROOT.stat().st_mode & 0o077:
            return
        tmp = path.with_name(path.name + '.tmp')
        payload = {'version': 1, 'cached_at': cached_at, 'result': result}
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        try:
            with os.fdopen(fd, 'w') as f:
                json.dump(payload, f, sort_keys=True)
                f.write('\n')
                f.flush()
                os.fsync(f.fileno())
            os.chmod(tmp, 0o600)
            os.replace(tmp, path)
        finally:
            if tmp.exists():
                try:
                    tmp.unlink()
                except OSError:
                    pass
    except OSError:
        pass


def _zero(value):
    if value is None or isinstance(value, bool):
        return False
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return False
    return d.is_finite() and d == 0


def _row_zero_price(row):
    pricing = row.get('pricing') or {}
    if not isinstance(pricing, dict) or not pricing:
        return False
    keys = [k for k in ('prompt', 'completion', 'input', 'output') if k in pricing]
    if not keys:
        return False
    # For chat models both sides must be zero. For single-price entries accept
    # the pricing keys that are actually present.
    pair = [k for k in ('prompt', 'completion') if k in pricing] or [k for k in ('input', 'output') if k in pricing]
    return bool(pair) and all(_zero(pricing.get(k)) for k in pair)


def fetch_payload(url, key_name, bindings=BINDINGS):
    headers = {'Accept': 'application/json', 'User-Agent': 'Falsework-model-discovery-v1'}
    if key_name:
        cfg = json.loads(bindings.read_text())
        if bindings.is_symlink() or bindings.stat().st_mode & 0o077 or cfg.get('version') != 0:
            raise PermissionError('private versioned bindings required')
        ref = cfg.get(key_name)
        if not ref:
            raise ValueError('credential binding missing: ' + key_name)
        token = fetch_secret(ref)
        if not token:
            raise ValueError('credential unavailable: ' + key_name)
        headers['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(url, headers=headers)
    # No redirects: credentials must never be forwarded to a different origin.
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=12) as response:
        payload = json.load(response)
    if not isinstance(payload, dict) or payload.get('success') is False:
        raise ValueError('provider returned unsuccessful catalogue')
    return payload


def vercel_free_credit_allowlist():
    # Live public models page embeds availableToFreeTier for every model.
    try:
        req = urllib.request.Request(VERCEL_MODELS_PAGE, headers={'User-Agent': 'Falsework-model-discovery-v1'})
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=15) as r:
            page = r.read(8_000_000).decode('utf-8', 'ignore')
        pairs = re.findall(r'\\"copyString\\":\\"([^\\"]+)\\".{0,8000}?\\"availableToFreeTier\\":(true|false)', page, flags=re.S)
        allowed = {ident for ident, flag in pairs if flag == 'true'}
        if allowed:
            return allowed, dt.datetime.now(dt.timezone.utc).isoformat()
    except (OSError, ValueError, urllib.error.URLError):
        pass
    # Dated local fallback if the public page is unavailable.
    try:
        doc = json.loads(VERCEL_INVENTORY.read_text())
        rows = doc['vercel']['free_chat_models']
        allowed = {r['model_id'] for r in rows
                   if isinstance(r, dict) and r.get('public_free_credit') is True
                   and isinstance(r.get('model_id'), str)}
        observed = doc.get('observed_date_utc')
        if not allowed:
            raise ValueError('empty free-credit allowlist')
        return allowed, observed
    except (OSError, ValueError, KeyError, TypeError):
        return set(), None


def classify_kind(provider, row, meta_description=None):
    ident = str(row.get('id') or '')
    name = str(row.get('name') or ident)
    desc = str(meta_description or row.get('description') or '')
    lower = (ident + ' ' + name + ' ' + desc).lower()
    if provider == 'axforge':
        typ = str(row.get('type') or '').lower()
        return {'chat': 'text', 'decision': 'decision', 'embedding': 'embedding'}.get(typ, 'other')
    if provider == 'groq':
        return 'text' if ident in GROQ_GENERAL_PURPOSE else 'other'
    if provider == 'cloudflare':
        task = row.get('task')
        if isinstance(task, dict):
            task = task.get('name')
        if task in ('Text Embeddings', 'Multimodal Embeddings'):
            return 'embedding'
        if task in ('Text Classification',):
            return 'decision'
        if task in ('Text Generation', 'Translation'):
            return 'text'
        return 'other'
    if provider == 'vercel':
        typ = row.get('type')
        if typ == 'language':
            return 'text'
        if typ == 'embedding':
            return 'embedding'
        if typ in ('evaluation', 'reranking', 'extraction'):
            return 'decision'
        return 'other'
    if provider == 'mistral':
        caps = row.get('capabilities') or {}
        if caps.get('embedding'):
            return 'embedding'
        if caps.get('classification') or caps.get('moderation'):
            return 'decision'
        if (caps.get('completion_chat') or caps.get('completion_fim') or not caps) and not any(
                caps.get(k) for k in ('audio_speech', 'audio_transcription',
                                      'audio_transcription_realtime', 'ocr')):
            return 'text'
        if any(caps.get(k) for k in ('audio', 'audio_speech', 'audio_transcription',
                                     'audio_transcription_realtime', 'ocr')):
            return 'other'
        return 'text'
    if provider == 'phoenix-grove':
        typ = row.get('type')
        if typ == 'embedding':
            return 'embedding'
        if typ == 'chat':
            return 'text'
        return 'other'
    if provider == 'openrouter':
        arch = row.get('architecture') or {}
        outs = arch.get('output_modalities') or []
        modality = str(arch.get('modality') or '').lower()
        if 'embedding' in modality:
            return 'embedding'
        out_bound = outs if isinstance(outs, list) else []
        is_text_output = (out_bound == ['text']) or (not out_bound and modality.endswith('->text'))
        if is_text_output:
            if any(k in lower for k in ('decision', 'decide', 'rerank', 'classif',
                                        'moderation', 'guard', 'extract', 'toolcall')):
                return 'decision'
            return 'text'
        return 'other'
    # Generic providers (Vaaya/NVIDIA/OVHcloud/Cerebras/DeepSeek).
    if 'embedding' in lower or re.search(r'(^|[^a-z])embed', lower):
        return 'embedding'
    if any(k in lower for k in ('decision', 'decide', 'decider', 'rerank', 'classif',
                                'moderation', 'guard', 'extract', 'judge', 'evaluat',
                                'toolcall')):
        return 'decision'
    if any(k in lower for k in ('whisper', 'kokoro', 'tts', 'speech', 'audio',
                                'transcrib', 'lyria', 'image', 'video', 'ocr', 'music',
                                'voice')):
        return 'other'
    return 'text'


def plan_filter_metadata(provider, allowlist_observed=None, all_plans=False):
    if provider == 'axforge':
        return {'name': 'AxForge account catalogue', 'rule': 'authenticated catalogue; free token allowance not yet verified', 'source': 'authenticated AxForge models endpoint'}
    if provider == 'groq':
        return {'name': 'Groq free tier', 'rule': 'general-purpose models in default text view; active catalogue is not remaining quota', 'source': 'authenticated Groq model catalogue', 'usage': {'unit': 'requests and tokens', 'limits': 'model-specific RPM/RPD/TPM/TPD', 'remaining': 'unknown until metered observation', 'refresh': 'metered request required for rate-limit headers'}}
    if provider == 'vaaya':
        return {'name': 'free daily limit', 'rule': 'zero-price / :free / free-plan metadata',
                'source': 'provider catalogue'}
    if provider == 'openrouter':
        return {'name': 'free model variants', 'rule': 'zero-price / :free variants',
                'source': 'provider catalogue', 'note': 'Free variants are time/rate limited; not credit-wallet funded.'}
    if provider == 'cloudflare':
        return {'name': 'Workers AI free plan', 'rule': 'all Workers AI models under the free daily neuron allowance',
                'source': 'provider catalogue; operator-confirmed free billing plan'}
    if provider == 'vercel':
        return {'name': 'Vercel AI Gateway free tier',
                'rule': 'public availableToFreeTier=true only; zero-price alone does not prove free-credit eligibility',
                'source': VERCEL_MODELS_PAGE, 'observed_at': allowlist_observed}
    if provider == 'mistral':
        return {'name': 'Mistral Vibe FREE plan',
                'rule': 'live model-catalog entries with requires=null',
                'source': MISTRAL_MODEL_CATALOG}
    if provider == 'phoenix-grove':
        return {'name': 'Phoenix Grove Taster (observed included models)',
                'rule': 'observed included Taster chat models; wider catalogue is not Taster entitlement',
                'included': sorted(PHOENIX_TASTER_INCLUDED)}
    return {'name': 'all catalogue models', 'rule': 'no provider free-plan filter configured'}


def _clean_model(provider, row, meta_description=None, plan_reason=None, plan_eligible=True):
    ident = str(row.get('id') or row.get('name') or '')
    task = row.get('task')
    if isinstance(task, dict):
        task = task.get('name')
    model = {
        'id': ident,
        'kind': classify_kind(provider, row, meta_description),
        'free_label': bool(ident.endswith(':free') or _row_zero_price(row)),
        'plan_eligible': bool(plan_eligible),
    }
    if isinstance(row.get('name'), str) and row.get('name') != ident:
        model['name'] = row['name']
    if isinstance(task, str):
        model['task'] = task
    if isinstance(row.get('type'), str):
        model['type'] = row['type']
    if isinstance(row.get('owned_by'), str):
        model['owned_by'] = row['owned_by']
    aliases = [a for a in (row.get('aliases') or []) if isinstance(a, str)]
    if aliases:
        model['aliases'] = aliases
    description = meta_description or row.get('description')
    if isinstance(description, str) and description.strip():
        model['description'] = description.strip()[:240]
    if plan_reason:
        model['plan_reason'] = plan_reason
    return model


def _discover_live(provider, bindings=BINDINGS, kind='text', all_plans=False):
    if provider not in PROVIDERS:
        raise ValueError('unknown provider')
    if kind == 'coding':
        kind = 'text'
    if kind not in KINDS:
        raise ValueError('unsupported kind')
    url, key = PROVIDERS[provider]
    payload = fetch_payload(url, key, bindings)
    rows = payload.get('result') if provider == 'cloudflare' else payload.get('data')
    if not isinstance(rows, list):
        raise ValueError('provider catalogue missing model list')
    raw_rows = list(rows)
    catalogue_count = len(rows)
    allowlist_observed = None
    free_entries = None
    meta = {}

    if provider == 'vaaya':
        meta = {m['name']: m for m in payload.get('models', [])
                if isinstance(m, dict) and isinstance(m.get('name'), str)}
        seen = {r.get('id') for r in rows if isinstance(r, dict)}
        for name, m in meta.items():
            if name not in seen:
                rows.append({'id': name, 'name': name, 'description': m.get('description'),
                             'task': None, 'pricing': None})
        catalogue_count = len([r for r in rows if isinstance(r, dict) and r.get('id')])
        for r in rows:
            if isinstance(r, dict) and r.get('id') in meta:
                r['_meta_description'] = meta[r['id']].get('description')
    elif provider == 'mistral':
        api_rows = list(rows)
        if not all_plans:
            plan_payload = fetch_payload(MISTRAL_MODEL_CATALOG, MISTRAL_PLAN_BINDING, bindings)
            plan_entries = [e for e in plan_payload.get('models', [])
                            if isinstance(e, dict) and isinstance(e.get('id'), str)
                            and e.get('requires') is None]
            api_by_id = {r.get('id'): r for r in api_rows if isinstance(r, dict)}
            rows = []
            for e in plan_entries:
                match = None
                for cand in [e['id']] + [a for a in (e.get('aliases') or []) if isinstance(a, str)]:
                    if cand in api_by_id:
                        match = api_by_id[cand]
                        break
                row = dict(match) if match else {}
                row['id'] = e['id']
                if isinstance(e.get('label'), str):
                    row['name'] = e['label']
                if not row.get('description') and isinstance(e.get('description'), str):
                    row['description'] = e['description']
                row['aliases'] = [a for a in (e.get('aliases') or []) if isinstance(a, str)]
                if not row.get('capabilities'):
                    row['capabilities'] = {'completion_chat': True}
                rows.append(row)
            free_entries = len(rows)
        else:
            rows = api_rows
    elif provider == 'phoenix-grove':
        pass
    elif provider == 'openrouter':
        pass
    elif provider == 'cloudflare':
        pass

    vercel_allowed = set()
    if provider == 'vercel':
        vercel_allowed, allowlist_observed = vercel_free_credit_allowlist()

    result = []
    plan_eligible_count = 0
    for row in rows:
        if not isinstance(row, dict):
            continue
        ident = row.get('name') if provider == 'cloudflare' else row.get('id')
        # Cloudflare rows carry both id and name; the public model id is name.
        if provider == 'cloudflare':
            ident = row.get('name') if isinstance(row.get('name'), str) else row.get('id')
            row = dict(row)
            row['id'] = ident
        if not isinstance(ident, str) or not ident:
            continue
        meta_desc = row.get('_meta_description')
        if all_plans:
            eligible, reason = True, 'all_plans'
        elif provider == 'vaaya':
            eligible = _row_zero_price(row) or ident.endswith(':free') or ident == 'vaaya/free' or (
                isinstance(meta_desc, str) and 'free up to a daily limit' in meta_desc.lower())
            reason = 'free_plan' if eligible else 'not_free_plan'
        elif provider == 'openrouter':
            eligible = ident.endswith(':free') or _row_zero_price(row)
            reason = 'free_variant' if eligible else 'paid_variant'
        elif provider == 'cloudflare':
            eligible, reason = True, 'workers_ai_free_plan'
        elif provider == 'vercel':
            eligible = ident in vercel_allowed
            reason = 'available_to_free_tier' if eligible else 'not_free_tier'
        elif provider == 'mistral':
            eligible, reason = True, 'vibe_free_plan'
        elif provider == 'groq':
            eligible = ident in GROQ_GENERAL_PURPOSE
            reason = 'general_purpose_free_plan' if eligible else 'specialized_model'
        elif provider == 'phoenix-grove':
            eligible = ident in PHOENIX_TASTER_INCLUDED
            reason = 'taster_included' if eligible else 'not_in_observed_taster_set'
        else:
            eligible, reason = True, 'no_plan_filter'
        if not eligible:
            continue
        plan_eligible_count += 1
        model = _clean_model(provider, row, meta_description=meta_desc,
                             plan_reason=reason, plan_eligible=True)
        if kind != 'all' and model['kind'] != kind:
            continue
        result.append(model)

    info = plan_filter_metadata(provider, allowlist_observed, all_plans)
    if provider == 'vercel':
        info['free_credit_allowlist_count'] = len(vercel_allowed)
    if provider == 'mistral' and free_entries is not None:
        info['free_plan_catalog_count'] = free_entries
    return {
        'provider': provider, 'discovery': 'provider_native', 'credential_binding': key,
        'plan_filter': info, 'filters': {'kind': kind, 'free_plan_only': not all_plans},
        'catalogue_count': catalogue_count, 'plan_eligible_count': plan_eligible_count,
        'count': len(result), 'models': result,
        'entitlement_verified': False, 'inference_qualified': False,
        'admission_authority': False,
    }


def discover(provider, bindings=BINDINGS, kind='text', all_plans=False):
    """Fetch live; if that fails, return the last cached result with error/time."""
    if provider not in PROVIDERS:
        raise ValueError('unknown provider')
    if kind == 'coding':
        kind = 'text'
    if kind not in KINDS:
        raise ValueError('unsupported kind')
    attempted = _now_iso()
    path = _cache_path(provider, kind, all_plans)
    try:
        result = _discover_live(provider, bindings, kind, all_plans)
    except (OSError, ValueError, PermissionError, urllib.error.URLError) as exc:
        cached = _load_cache(path)
        if cached is None:
            raise
        cached_at = cached.pop('_cached_at', None)
        result = cached
        result['stale'] = True
        result['update'] = {'attempted_at': attempted, 'refreshed_at': None, 'ok': False,
                            'error': type(exc).__name__, 'last_updated': cached_at,
                            'source': 'cache'}
        return result
    completed = _now_iso()
    result['update'] = {'attempted_at': attempted, 'refreshed_at': completed, 'ok': True,
                        'error': None, 'last_updated': completed, 'source': 'live'}
    result.pop('stale', None)
    cached_payload = {k: v for k, v in result.items() if k not in ('update', 'stale')}
    _save_cache(path, cached_payload, completed)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', choices=sorted(PROVIDERS), required=True)
    parser.add_argument('--kind', choices=('text', 'coding', 'decision', 'embedding', 'other', 'all'), default='text',
                        help='model category to show (default: text/coding)')
    parser.add_argument('--all-plans', action='store_true',
                        help='show the full provider catalogue instead of the default free/taster plan subset')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        result = discover(args.provider, kind=args.kind, all_plans=args.all_plans)
    except (OSError, ValueError, PermissionError, urllib.error.URLError) as exc:
        print(json.dumps({'provider': args.provider, 'status': 'discovery_failed',
                          'error_type': type(exc).__name__,
                          'update': {'ok': False, 'error': type(exc).__name__, 'last_updated': None}}))
        return 2
    if args.json:
        print(json.dumps(result))
    else:
        plan = result['plan_filter']
        update = result.get('update') or {}
        print('%s: %d shown of %d catalogue (kind=%s, free_plan_only=%s, plan=%s)' % (
            args.provider, result['count'], result['catalogue_count'], result['filters']['kind'],
            result['filters']['free_plan_only'], plan.get('name')))
        if update.get('ok'):
            print('updated: %s (live)' % update.get('refreshed_at'))
        else:
            print("CAN'T UPDATE: %s; last_updated: %s" % (
                update.get('error'), update.get('last_updated') or 'unknown'))
        for model in result['models']:
            extra = model.get('task') or model.get('type')
            print('  ' + model['id'] + ' [' + model['kind'] + (']' if not extra else '; ' + extra + ']'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
