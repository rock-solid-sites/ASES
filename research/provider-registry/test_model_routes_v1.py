"""Offline tests: cached evidence cannot become model admission."""
import unittest
from model_routes_v1 import routes

CAT={'credential_binding':'cerebras_gmail','catalogue_count':3,'count':1,'models':[{'id':'gpt-oss-120b'}]}

class RouteTests(unittest.TestCase):
    def test_gmail_account_is_not_primary(self):
        usage={'state':'usage_only','observed_at':'2026-12-19T00:00:00+00:00','accounts':[
            {'account':'cerebras:primary','http_status':402,'inference_available':False},
            {'account':'cerebras:gmail','http_status':200,'inference_available':True}]}
        result=routes('cerebras',discover_fn=lambda p:CAT,overview_fn=lambda *a,**k:[usage],launcher_fn=lambda:set())
        self.assertEqual(result['usage']['account']['account'],'cerebras:gmail')
        self.assertFalse(result['model_route_qualified'])
        self.assertFalse(result['admission_authority'])
    def test_missing_cache_is_unknown(self):
        result=routes('cerebras',discover_fn=lambda p:CAT,overview_fn=lambda *a,**k:[],launcher_fn=lambda:set())
        self.assertEqual(result['usage']['state'],'unknown')
        self.assertIsNone(result['usage']['account'])
    def test_primary_account_is_separate(self):
        usage={'state':'usage_only','accounts':[{'account':'cerebras:primary','http_status':402}]}
        result=routes('cerebras-primary',discover_fn=lambda p:dict(CAT,credential_binding='cerebras'),overview_fn=lambda *a,**k:[usage],launcher_fn=lambda:set())
        self.assertEqual(result['usage']['account']['http_status'],402)
        self.assertEqual(result['credential_binding'],'cerebras')
    def test_unknown_provider_rejected(self):
        with self.assertRaises(ValueError):routes('not-a-provider')

if __name__=='__main__':unittest.main()
