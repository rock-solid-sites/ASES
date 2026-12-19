"""Offline tests for provider-native Console model discovery."""
import io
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
    def test_cloudflare_filter_and_binding(self):
        payload = {'success': True, 'result': [
            {'name':'@cf/test/text','task':{'name':'Text Generation'}},
            {'name':'@cf/test/embed','task':{'name':'Text Embeddings'}},
            {'name':'@cf/test/image','task':{'name':'Text-to-Image'}}]}
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/'bindings.json'
            path.write_text(json.dumps({'version':0,'cloudflare_workers_ai':'ref'}))
            path.chmod(0o600)
            opener = FakeOpener(payload)
            with patch.object(discovery, 'fetch_secret', return_value='fixture-token'), patch('urllib.request.build_opener', return_value=opener):
                result = discovery.discover('cloudflare', path)
            self.assertEqual((result['catalogue_count'],result['count']), (3,2))
            self.assertEqual(result['credential_binding'], 'cloudflare_workers_ai')
            self.assertEqual(opener.request.get_header('Authorization'), 'Bearer fixture-token')
            self.assertFalse(result['entitlement_verified'])
            self.assertFalse(result['admission_authority'])
    def test_cerebras_funded_account_binding(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/'bindings.json'
            path.write_text(json.dumps({'version':0,'cerebras':'primary','cerebras_gmail':'funded'}))
            path.chmod(0o600)
            opener = FakeOpener({'data':[{'id':'gpt-oss-120b'}]})
            seen=[]
            def secret(ref):
                seen.append(ref)
                return 'fixture-token'
            with patch.object(discovery,'fetch_secret',side_effect=secret), patch('urllib.request.build_opener',return_value=opener):
                result=discovery.discover('cerebras',path)
            self.assertEqual(seen,['funded'])
            self.assertEqual(result['count'],1)
            self.assertEqual(result['credential_binding'],'cerebras_gmail')
    def test_rejects_world_readable_bindings(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'bindings.json'
            path.write_text(json.dumps({'version':0,'deepseek':'ref'}))
            path.chmod(0o644)
            with self.assertRaises(PermissionError):
                discovery.discover('deepseek',path)
    def test_rejects_invalid_payload(self):
        opener=FakeOpener({'data':None})
        with patch('urllib.request.build_opener',return_value=opener):
            with self.assertRaises(ValueError):
                discovery.discover('nvidia')

if __name__=='__main__':
    unittest.main()
