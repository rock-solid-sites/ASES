import unittest
from route_eligibility_v1 import classify

MODEL = {'launchers': [{'launcher': 'opencode'}]}


class EligibilityTests(unittest.TestCase):
    def test_deepseek_positive_balance_is_candidate_not_admission(self):
        v = classify('deepseek', {'state': 'observed_headroom', 'balances': [{'total_balance': '0.69'}]}, 'observed', MODEL)
        self.assertEqual(v['funding_evidence'], 'positive_reported_balance')
        self.assertTrue(v['route_candidate'])
        self.assertFalse(v['invocation_qualified'])

    def test_zero_or_stale_not_candidate(self):
        for state in ('stale', 'unknown', 'exhausted', 'refresh_failed'):
            self.assertFalse(classify('deepseek', {'state': state}, 'observed', MODEL)['route_candidate'])

    def test_cerebras_gmail_success_not_credit(self):
        v = classify('cerebras', {'state': 'usage_only', 'account': {'inference_available': True}}, 'observed', MODEL)
        self.assertEqual(v['funding_evidence'], 'inference_observed_balance_unknown')
        self.assertFalse(v['route_candidate'])

    def test_cerebras_primary_402_unavailable(self):
        v = classify('cerebras-primary', {'state': 'usage_only', 'account': {'http_status': 402}}, 'observed', MODEL)
        self.assertEqual(v['funding_evidence'], 'unavailable')

    def test_no_launcher_still_route_candidate_not_admission(self):
        v = classify('deepseek', {'state': 'observed_headroom', 'balances': [{'total_balance': '1'}]},
                     'observed', {'launchers': []})
        self.assertTrue(v['route_candidate'])
        self.assertFalse(v['launcher_required'])
        self.assertEqual(v['launcher_evidence'], 'not_catalogued')
        self.assertFalse(v['admission_authority'])

    def test_invalid_balance_never_positive(self):
        self.assertFalse(classify('deepseek', {'state': 'observed_headroom', 'balances': [{'total_balance': 'NaN'}]}, 'observed', MODEL)['route_candidate'])


if __name__ == '__main__':
    unittest.main()
