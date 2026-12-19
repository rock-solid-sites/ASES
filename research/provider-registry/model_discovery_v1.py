"""Read-only provider-native model enumeration. Discovery is not entitlement or admission."""
import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

from live_observation_v0 import fetch_secret

BINDINGS = Path('/root/.config/ases/resource-solver/bindings.json')
from cloudflare_usage_v1 import ACCOUNT_ID as CLOUDFLARE_ACCOUNT
PROVIDERS = {
    'cerebras': ('https://api.cerebras.ai/v1/models', 'cerebras_gmail'),
    'cerebras-primary': ('https://api.cerebras.ai/v1/models', 'cerebras'),
    'cloudflare': ('https://api.cloudflare.com/client/v4/accounts/' + CLOUDFLARE_ACCOUNT + '/ai/models/search', 'cloudflare_workers_ai'),
    'deepseek': ('https://api.deepseek.com/models', 'deepseek'),
    'mistral': ('https://api.mistral.ai/v1/models', 'mistral'),
    'phoenix-grove': ('https://api.pgsgrove.com/v1/models', 'phoenix-grove'),
    'openrouter': ('https://openrouter.ai/api/v1/models', 'openrouter'),
    'vercel': ('https://ai-gateway.vercel.sh/v1/models', 'vercel'),
    'vaaya': ('https://vaaya.ai/api/llm/v1/models', None),
    'nvidia': ('https://integrate.api.nvidia.com/v1/models', None),
    'ovhcloud': ('https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/models', None),
}
VISIBLE = {'Text Generation', 'Text Embeddings', 'Multimodal Embeddings'}

def discover(provider, bindings=BINDINGS):
    url, key = PROVIDERS[provider]
    headers = {'Accept': 'application/json', 'User-Agent': 'Falsework-model-discovery-v1'}
    if key:
        cfg = json.loads(bindings.read_text())
        if bindings.is_symlink() or bindings.stat().st_mode & 0o077 or cfg.get('version') != 0:
            raise PermissionError('private versioned bindings required')
        ref = cfg.get(key)
        if not ref:
            raise ValueError('credential binding missing: ' + key)
        token = fetch_secret(ref)
        if not token:
            raise ValueError('credential unavailable: ' + key)
        headers['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(url, headers=headers)
    # No redirects: credentials must never be forwarded to a different origin.
    from live_observation_v0 import NoRedirect
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=12) as response:
        payload = json.load(response)
    if not isinstance(payload, dict) or payload.get('success') is False:
        raise ValueError('provider returned unsuccessful catalogue')
    rows = payload.get('result') if provider == 'cloudflare' else payload.get('data')
    if not isinstance(rows, list):
        raise ValueError('provider catalogue missing model list')
    result = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        ident = row.get('name') if provider == 'cloudflare' else row.get('id')
        if not isinstance(ident, str) or not ident:
            continue
        task = row.get('task')
        if isinstance(task, dict):
            task = task.get('name')
        if provider == 'cloudflare' and task not in VISIBLE:
            continue
        result.append({'id': ident, 'task': task if isinstance(task, str) else None,
                       'free_label': ident.endswith(':free')})
    return {'provider': provider, 'discovery': 'provider_native', 'credential_binding': key,
            'catalogue_count': len(rows), 'count': len(result), 'models': result,
            'entitlement_verified': False, 'inference_qualified': False,
            'admission_authority': False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', choices=sorted(PROVIDERS), required=True)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        result = discover(args.provider)
    except (OSError, ValueError, PermissionError, urllib.error.URLError) as exc:
        print(json.dumps({'provider': args.provider, 'status': 'discovery_failed', 'error_type': type(exc).__name__}))
        return 2
    if args.json:
        print(json.dumps(result))
    else:
        print('%s: %d discovered models (entitlement unverified)' % (args.provider, result['count']))
        for model in result['models']:
            print('  ' + model['id'] + (' [' + model['task'] + ']' if model['task'] else ''))
    return 0

if __name__ == '__main__':
    sys.exit(main())
