"""Offline tests for provider-native Console model discovery."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import model_discovery_v1 as discovery


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, *args):
        return json.dumps(self.payload).encode()


class FakeOpener:
    def __init__(self, payload):
        self.payload = payload
        self.request = None

    def open(self, req, timeout):
        self.request = req
        return FakeResponse(self.payload)


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cache_patch = patch.object(discovery, 'CACHE_ROOT', Path(self.tmp.name) / 'cache')
        self.cache_patch.start()
        self.addCleanup(self.cache_patch.stop)

    def bindings(self, **values):
        path = Path(self.tmp.name) / 'bindings.json'
        payload = {'version': 0}
        payload.update(values)
        path.write_text(json.dumps(payload))
        path.chmod(0o600)
        return path

    def test_cloudflare_filter_and_binding(self):
        payload = {'success': True, 'result': [
            {'name': '@cf/test/text', 'task': {'name': 'Text Generation'}},
            {'name': '@cf/test/embed', 'task': {'name': 'Text Embeddings'}},
            {'name': '@cf/test/image', 'task': {'name': 'Text-to-Image'}}]}
        path = self.bindings(cloudflare_workers_ai='ref')
        opener = FakeOpener(payload)
        with patch.object(discovery, 'fetch_secret', return_value='fixture-token'), \
                patch('urllib.request.build_opener', return_value=opener):
            result = discovery.discover('cloudflare', path)
            embedding = discovery.discover('cloudflare', path, kind='embedding')
            everything = discovery.discover('cloudflare', path, kind='all')
        self.assertEqual((result['catalogue_count'], result['count']), (3, 1))
        self.assertEqual(embedding['count'], 1)
        self.assertEqual(everything['count'], 3)
        self.assertEqual(result['credential_binding'], 'cloudflare_workers_ai')
        self.assertEqual(opener.request.get_header('Authorization'), 'Bearer fixture-token')
        self.assertTrue(result['update']['ok'])
        self.assertFalse(result['entitlement_verified'])
        self.assertFalse(result['admission_authority'])

    def test_cerebras_funded_account_binding(self):
        path = self.bindings(cerebras='primary', cerebras_gmail='funded')
        opener = FakeOpener({'data': [{'id': 'gpt-oss-120b'}]})
        seen = []

        def secret(ref):
            seen.append(ref)
            return 'fixture-token'

        with patch.object(discovery, 'fetch_secret', side_effect=secret), \
                patch('urllib.request.build_opener', return_value=opener):
            result = discovery.discover('cerebras', path)
        self.assertEqual(seen, ['funded'])
        self.assertEqual(result['count'], 1)
        self.assertEqual(result['credential_binding'], 'cerebras_gmail')

    def test_rejects_world_readable_bindings(self):
        path = Path(self.tmp.name) / 'bindings.json'
        path.write_text(json.dumps({'version': 0, 'deepseek': 'ref'}))
        path.chmod(0o644)
        with self.assertRaises(PermissionError):
            discovery.discover('deepseek', path)

    def test_rejects_invalid_payload(self):
        opener = FakeOpener({'data': None})
        path = self.bindings()
        with patch('urllib.request.build_opener', return_value=opener):
            with self.assertRaises(ValueError):
                discovery.discover('ovhcloud', path)

    def test_vaaya_free_plan_and_kind_filters(self):
        payload = {'data': [
            {'id': 'vaaya/free', 'pricing': {'prompt': '0', 'completion': '0'}},
            {'id': 'paid/model', 'pricing': {'prompt': '1', 'completion': '1'}},
            {'id': 'qwen/embed:free', 'pricing': {'prompt': '0', 'completion': '0'}}],
            'models': [
                {'name': 'meta/free-decision', 'description': 'Decision model, free up to a daily limit'},
                {'name': 'meta/paid-decision', 'description': 'Decision model'}]}
        path = self.bindings(vaaya='ref')
        opener = FakeOpener(payload)
        with patch.object(discovery, 'fetch_secret', return_value='token'), \
                patch('urllib.request.build_opener', return_value=opener):
            default = discovery.discover('vaaya', path)
            embedding = discovery.discover('vaaya', path, kind='embedding')
            decision = discovery.discover('vaaya', path, kind='decision')
            paid_decision = discovery.discover('vaaya', path, kind='decision', all_plans=True)
            everything = discovery.discover('vaaya', path, kind='all', all_plans=True)
        self.assertEqual([m['id'] for m in default['models']], ['vaaya/free'])
        self.assertEqual([m['id'] for m in embedding['models']], ['qwen/embed:free'])
        self.assertEqual([m['id'] for m in decision['models']], ['meta/free-decision'])
        self.assertIn('meta/paid-decision', [m['id'] for m in paid_decision['models']])
        self.assertEqual(everything['count'], 5)

    def test_openrouter_free_variants_only(self):
        payload = {'data': [
            {'id': 'free/text:free', 'architecture': {'modality': 'text->text', 'output_modalities': ['text']},
             'pricing': {'prompt': '0', 'completion': '0'}},
            {'id': 'paid/text', 'architecture': {'modality': 'text->text', 'output_modalities': ['text']},
             'pricing': {'prompt': '0.1', 'completion': '0.2'}},
            {'id': 'free/image:free', 'architecture': {'modality': 'text->image', 'output_modalities': ['image']},
             'pricing': {'prompt': '0', 'completion': '0'}}]}
        path = self.bindings(openrouter='ref')
        opener = FakeOpener(payload)
        with patch.object(discovery, 'fetch_secret', return_value='token'), \
                patch('urllib.request.build_opener', return_value=opener):
            default = discovery.discover('openrouter', path)
            allp = discovery.discover('openrouter', path, all_plans=True)
        self.assertEqual([m['id'] for m in default['models']], ['free/text:free'])
        self.assertEqual([m['id'] for m in allp['models']], ['free/text:free', 'paid/text'])

    def test_mistral_free_plan_catalog_and_bindings(self):
        api_payload = {'data': [
            {'id': 'free-chat', 'name': 'Free Chat', 'capabilities': {'completion_chat': True}},
            {'id': 'paid-chat', 'name': 'Paid Chat', 'capabilities': {'completion_chat': True}}]}
        plan_payload = {'models': [
            {'id': 'free-chat', 'label': 'Free Chat', 'aliases': ['free-alias'], 'requires': None},
            {'id': 'paid-chat', 'label': 'Paid Chat', 'aliases': [], 'requires': {'kind': 'higher_plan'}}]}
        calls = []

        def fake_fetch(url, key, bindings):
            calls.append((url, key))
            return plan_payload if 'model-catalog' in url else api_payload

        path = self.bindings(mistral_api='api', mistral='vibe')
        with patch.object(discovery, 'fetch_payload', side_effect=fake_fetch):
            free = discovery.discover('mistral', path)
            full = discovery.discover('mistral', path, all_plans=True)
        self.assertEqual([m['id'] for m in free['models']], ['free-chat'])
        self.assertEqual([m['id'] for m in full['models']], ['free-chat', 'paid-chat'])
        self.assertIn((discovery.MISTRAL_MODEL_CATALOG, 'mistral'), calls)
        self.assertIn((discovery.PROVIDERS['mistral'][0], 'mistral_api'), calls)
        self.assertEqual(free['plan_filter']['free_plan_catalog_count'], 1)

    def test_vercel_free_tier_allowlist(self):
        payload = {'data': [
            {'id': 'free/chat', 'type': 'language', 'name': 'Free Chat'},
            {'id': 'paid/chat', 'type': 'language', 'name': 'Paid Chat'},
            {'id': 'free/embed', 'type': 'embedding', 'name': 'Free Embed', 'pricing': {'input': '0', 'output': '0'}}]}
        path = self.bindings(vercel='ref')
        opener = FakeOpener(payload)
        with patch.object(discovery, 'fetch_secret', return_value='token'), \
                patch('urllib.request.build_opener', return_value=opener), \
                patch.object(discovery, 'vercel_free_credit_allowlist', return_value=({'free/chat'}, '2026-12-20T00:00:00+00:00')):
            default = discovery.discover('vercel', path)
            embedding = discovery.discover('vercel', path, kind='embedding')
        self.assertEqual([m['id'] for m in default['models']], ['free/chat'])
        self.assertEqual([m['id'] for m in embedding['models']], [])  # Zero price alone is not a free-credit grant.
        self.assertEqual(default['plan_filter']['observed_at'], '2026-12-20T00:00:00+00:00')

    def test_phoenix_taster_included_only(self):
        payload = {'data': [
            {'id': 'glm-5.3-flash', 'type': 'chat'},
            {'id': 'other-chat', 'type': 'chat'},
            {'id': 'embed', 'type': 'embedding'}]}
        path = self.bindings(**{'phoenix-grove': 'ref'})
        opener = FakeOpener(payload)
        with patch.object(discovery, 'fetch_secret', return_value='token'), \
                patch('urllib.request.build_opener', return_value=opener):
            default = discovery.discover('phoenix-grove', path)
            full = discovery.discover('phoenix-grove', path, all_plans=True)
        self.assertEqual([m['id'] for m in default['models']], ['glm-5.3-flash'])
        self.assertEqual([m['id'] for m in full['models']], ['glm-5.3-flash', 'other-chat'])

    def test_failed_live_refresh_returns_cached_with_time_and_error(self):
        payload = {'success': True, 'result': [
            {'name': '@cf/test/text', 'task': {'name': 'Text Generation'}}]}
        path = self.bindings(cloudflare_workers_ai='ref')
        opener = FakeOpener(payload)
        with patch.object(discovery, 'fetch_secret', return_value='token'), \
                patch('urllib.request.build_opener', return_value=opener):
            live = discovery.discover('cloudflare', path)
        self.assertTrue(live['update']['ok'])
        with patch.object(discovery, 'fetch_payload', side_effect=ConnectionError('synthetic')):
            stale = discovery.discover('cloudflare', path)
        self.assertTrue(stale['stale'])
        self.assertFalse(stale['update']['ok'])
        self.assertEqual(stale['update']['error'], 'ConnectionError')
        self.assertEqual(stale['update']['last_updated'], live['update']['refreshed_at'])
        self.assertEqual(stale['count'], 1)


if __name__ == '__main__':
    unittest.main()
