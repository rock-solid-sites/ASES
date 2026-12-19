"""Exact-match launcher evidence tests; no live launcher required."""
import unittest
from launcher_evidence_v1 import annotate, opencode_catalogue

class LauncherTests(unittest.TestCase):
    def test_native_catalogue(self):
        class Result:
            stdout='cloudflare-workers-ai/@cf/test/model\ndeepseek/deepseek-flash\n'
        def run(argv,**kwargs):
            self.assertEqual(argv[-2:],['models','--standalone'])
            return Result()
        self.assertIn('deepseek/deepseek-flash',opencode_catalogue(run))
    def test_exact_match_and_unknown_prefix(self):
        entries=[{'id':'@cf/test/model'},{'id':'@cf/test/other'}]
        rows=annotate('cloudflare',entries,{'cloudflare-workers-ai/@cf/test/model'})
        self.assertEqual(len(rows[0]['launchers']),1)
        self.assertEqual(rows[1]['launchers'],[])
        self.assertFalse(rows[0]['launchers'][0]['invocation_qualified'])
        self.assertEqual(annotate('cerebras',entries,{'cerebras/@cf/test/model'})[0]['launchers'],[])

if __name__=='__main__':unittest.main()
