"""Offline tests: cached evidence cannot become model admission."""
import unittest
from pathlib import Path

from model_routes_v1 import routes

CAT = {'credential_binding': 'cerebras_gmail', 'catalogue_count': 3, 'count': 1,
       'models': [{'id': 'gpt-oss-120b'}]}
NO_STATE = Path('/nonexistent-route-test-state')


class RouteTests(unittest.TestCase):
    def test_gmail_account_is_not_primary(self):
        usage = {'state': 'usage_only', 'observed_at': '2026-12-19T00:00:00+00:00',
                 'accounts': [
                     {'account': 'cerebras:primary', 'http_status': 402, 'inference_available': False},
                     {'account': 'cerebras:gmail', 'http_status': 200, 'inference_available': True}]}
        result = routes('cerebras', discover_fn=lambda p: CAT,
                        overview_fn=lambda *a, **k: [usage],
                        launcher_fn=lambda: set(), state=NO_STATE)
        self.assertEqual(result['usage']['account']['account'], 'cerebras:gmail')
        self.assertFalse(result['model_route_qualified'])
        self.assertFalse(result['admission_authority'])

    def test_missing_cache_is_unknown(self):
        result = routes('cerebras', discover_fn=lambda p: CAT,
                        overview_fn=lambda *a, **k: [],
                        launcher_fn=lambda: set(), state=NO_STATE)
        self.assertEqual(result['usage']['state'], 'unknown')
        self.assertIsNone(result['usage']['account'])

    def test_primary_account_is_separate(self):
        usage = {'state': 'usage_only', 'accounts': [{'account': 'cerebras:primary', 'http_status': 402}]}
        result = routes('cerebras-primary',
                        discover_fn=lambda p: dict(CAT, credential_binding='cerebras'),
                        overview_fn=lambda *a, **k: [usage],
                        launcher_fn=lambda: set(), state=NO_STATE)
        self.assertEqual(result['usage']['account']['http_status'], 402)
        self.assertEqual(result['credential_binding'], 'cerebras')

    def test_unknown_provider_rejected(self):
        with self.assertRaises(ValueError):
            routes('not-a-provider')

    def test_refresh_success_replaces_cached_usage_with_timestamp(self):
        cached = {'provider': 'vercel', 'state': 'stale', 'observed_at': '2026-12-20T15:00:00+00:00'}
        fresh = {'provider': 'vercel', 'state': 'observed_headroom',
                 'observed_at': '2026-12-20T16:00:00+00:00', 'account': 'vercel:credential-scoped',
                 'credit_balance': {'currency': 'USD', 'remaining': '4.73', 'used': '0.27'}}
        calls = []

        def overview(state, bindings, providers=None, refresh=False, now=None):
            calls.append(refresh)
            return [fresh if refresh else cached]

        cat = dict(CAT, credential_binding='vercel', catalogue_count=1, count=1,
                   models=[{'id': 'free/chat'}],
                   update={'ok': True, 'refreshed_at': '2026-12-20T16:00:00+00:00'})
        result = routes('vercel', discover_fn=lambda p, **k: cat, overview_fn=overview,
                        launcher_fn=lambda: set(), state=NO_STATE)
        self.assertEqual(calls, [False, True])
        self.assertTrue(result['usage']['refresh_ok'])
        self.assertEqual(result['usage']['state'], 'observed_headroom')
        self.assertEqual(result['usage']['last_updated'], '2026-12-20T16:00:00+00:00')
        self.assertEqual(result['usage']['refreshed_at'], '2026-12-20T16:00:00+00:00')
        self.assertEqual(result['catalogue_update']['refreshed_at'], '2026-12-20T16:00:00+00:00')

    def test_refresh_failure_keeps_last_time_and_blocks_candidate(self):
        cached = {'provider': 'vercel', 'state': 'observed_headroom',
                  'observed_at': '2026-12-19T12:00:00+00:00', 'account': 'vercel:credential-scoped',
                  'credit_balance': {'currency': 'USD', 'remaining': '4.73', 'used': '0.27'}}

        def overview(state, bindings, providers=None, refresh=False, now=None):
            if refresh:
                raise TimeoutError('synthetic')
            return [cached]

        cat = dict(CAT, credential_binding='vercel', catalogue_count=1, count=1,
                   models=[{'id': 'free/chat', 'launchers': [{'launcher': 'opencode'}]}])
        result = routes('vercel', discover_fn=lambda p, **k: cat, overview_fn=overview,
                        launcher_fn=lambda: set(), state=NO_STATE)
        self.assertFalse(result['usage']['refresh_ok'])
        self.assertEqual(result['usage']['refresh_error'], 'TimeoutError')
        self.assertEqual(result['usage']['last_updated'], '2026-12-19T12:00:00+00:00')
        self.assertEqual(result['usage']['state'], 'refresh_failed')
        self.assertEqual(result['usage']['last_known_state'], 'observed_headroom')
        self.assertFalse(result['models'][0]['eligibility_evidence']['route_candidate'])

    def test_unsupported_refresh_reports_error_and_last_time(self):
        cached = {'provider': 'vaaya', 'state': 'usage_only',
                  'observed_at': '2026-12-19T19:14:56+00:00', 'account': 'vaaya:credential-scoped'}
        cat = dict(CAT, credential_binding='vaaya', catalogue_count=1, count=1,
                   models=[{'id': 'vaaya/free'}])
        result = routes('vaaya', discover_fn=lambda p, **k: cat,
                        overview_fn=lambda *a, **k: [cached],
                        launcher_fn=lambda: set(), state=NO_STATE)
        self.assertFalse(result['usage']['refresh_ok'])
        self.assertEqual(result['usage']['refresh_error'], 'refresh_not_supported')
        self.assertEqual(result['usage']['last_updated'], '2026-12-19T19:14:56+00:00')
        self.assertEqual(result['usage']['state'], 'refresh_unavailable')
        self.assertEqual(result['usage']['last_known_state'], 'usage_only')

    def test_provider_without_usage_adapter_reports_no_adapter(self):
        cat = dict(CAT, credential_binding='nvidia', catalogue_count=1, count=1,
                   models=[{'id': 'z-ai/glm-5.3-flash'}])

        def fail(*a, **k):
            raise AssertionError('overview should not be called')

        result = routes('nvidia', discover_fn=lambda p, **k: cat,
                        overview_fn=fail, launcher_fn=lambda: set(), state=NO_STATE)
        self.assertFalse(result['usage']['refresh_ok'])
        self.assertEqual(result['usage']['refresh_error'], 'no_usage_adapter')
        self.assertIsNone(result['usage']['last_updated'])

    def test_stale_refresh_is_not_shown_as_current(self):
        cached = {'provider': 'phoenix-grove', 'state': 'observed_headroom',
                  'observed_at': '2026-12-19T18:49:56+00:00'}
        fresh = {'provider': 'phoenix-grove', 'state': 'stale',
                 'observed_at': '2026-12-20T16:00:00+00:00'}

        def overview(state, bindings, providers=None, refresh=False, now=None):
            return [fresh if refresh else cached]

        cat = dict(CAT, credential_binding='phoenix-grove', catalogue_count=1, count=1,
                   models=[{'id': 'glm-5.3-flash'}])
        result = routes('phoenix-grove', discover_fn=lambda p, **k: cat, overview_fn=overview,
                        launcher_fn=lambda: set(), state=NO_STATE)
        self.assertFalse(result['usage']['refresh_ok'])
        self.assertEqual(result['usage']['refresh_error'], 'stale')
        self.assertEqual(result['usage']['state'], 'stale')
        self.assertEqual(result['usage']['last_updated'], '2026-12-20T16:00:00+00:00')
        self.assertFalse(result['models'][0]['eligibility_evidence']['route_candidate'])


if __name__ == '__main__':
    unittest.main()
