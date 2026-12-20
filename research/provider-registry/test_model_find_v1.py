"""Offline tests for aggregate model search and freshness reporting."""
import unittest
from unittest.mock import patch

import model_find_v1 as finder


class FindTests(unittest.TestCase):
    def test_default_excludes_unfunded_cerebras_primary(self):
        self.assertIn('cerebras', finder.ALL_PROVIDERS)
        self.assertNotIn('cerebras-primary', finder.ALL_PROVIDERS)
        self.assertIn('cerebras-primary', finder.PROVIDERS)  # Explicit diagnostics retained.

    def test_normalized_query_matches_model_name_and_aliases(self):
        def fake_discover(provider, kind='text', all_plans=False):
            return {
                'provider': provider, 'catalogue_count': 2, 'plan_eligible_count': 1,
                'plan_filter': {'name': 'fixture'},
                'update': {'ok': True, 'refreshed_at': '2026-12-20T16:00:00+00:00',
                           'error': None, 'last_updated': '2026-12-20T16:00:00+00:00'},
                'models': [
                    {'id': 'zai-glm-5-3-flash-vibe-free', 'aliases': ['glm-5-3-flash'], 'kind': 'text'},
                    {'id': 'unrelated-model', 'aliases': [], 'kind': 'text'}]}

        with patch.object(finder, 'discover', side_effect=fake_discover):
            result = finder.find('GLM-5.3-Flash', providers=['mistral'])
        self.assertEqual(len(result['results']), 1)
        item = result['results'][0]
        self.assertEqual([m['id'] for m in item['models']], ['zai-glm-5-3-flash-vibe-free'])
        self.assertTrue(item['update']['ok'])
        self.assertEqual(item['stale'], False)

    def test_stale_fallback_is_reported_with_last_update(self):
        def fake_discover(provider, kind='text', all_plans=False):
            return {
                'provider': provider, 'catalogue_count': 1, 'plan_eligible_count': 1,
                'plan_filter': {'name': 'fixture'}, 'stale': True,
                'update': {'ok': False, 'refreshed_at': None, 'error': 'ConnectionError',
                           'last_updated': '2026-12-19T12:00:00+00:00'},
                'models': [{'id': 'free/model', 'kind': 'text'}]}

        with patch.object(finder, 'discover', side_effect=fake_discover):
            result = finder.find('', providers=['vercel'])
        item = result['results'][0]
        self.assertTrue(item['stale'])
        self.assertFalse(item['update']['ok'])
        self.assertEqual(item['update']['last_updated'], '2026-12-19T12:00:00+00:00')

    def test_provider_failure_is_isolated(self):
        def fake_discover(provider, kind='text', all_plans=False):
            if provider == 'nvidia':
                raise TimeoutError('synthetic')
            return {'provider': provider, 'catalogue_count': 1, 'plan_eligible_count': 1,
                    'plan_filter': {'name': 'fixture'}, 'models': [
                        {'id': 'free/model', 'kind': 'text'}],
                    'update': {'ok': True, 'refreshed_at': 'now', 'last_updated': 'now'}}

        with patch.object(finder, 'discover', side_effect=fake_discover):
            result = finder.find('', providers=['vercel', 'nvidia'])
        self.assertEqual(len(result['results']), 1)
        self.assertEqual(len(result['errors']), 1)
        self.assertEqual(result['errors'][0]['provider'], 'nvidia')
        self.assertFalse(result['errors'][0]['update']['ok'])
        self.assertIsNone(result['errors'][0]['update']['last_updated'])

    def test_unknown_provider_rejected(self):
        with self.assertRaises(ValueError):
            finder.find('', providers=['not-a-provider'])


if __name__ == '__main__':
    unittest.main()
