import unittest
from structural_locality import imports
from implementation_use import candidates
def fs(**kw):return {k:{"lines":v.splitlines()} for k,v in kw.items()}
class Tests(unittest.TestCase):
    def test_calls(self):
        f=fs(**{"a.py":"from b import run\nrun()\nx: run","b.py":"def run():\n    pass"})
        c,_=candidates(f,imports(f)[0]);self.assertEqual([(x["symbol"],x["call_line"]) for x in c],[("run",2)])
    def test_shadow(self):
        f=fs(**{"a.py":"from b import run\ndef foo(run):\n    run()","b.py":"def run(): pass"})
        self.assertEqual(candidates(f,imports(f)[0])[0],[])
    def test_type(self):
        f=fs(**{"a.ts":"import { Data } from './b';\nconst x: Data = {};\n// Data()\nconst y = 'Data()';","b.ts":"export interface Data {}"})
        self.assertEqual(candidates(f,imports(f)[0])[0],[])
    def test_ts_call(self):
        f=fs(**{"a.ts":"import { run } from './b';\nrun();","b.ts":"export function run() {}"})
        c,_=candidates(f,imports(f)[0]);self.assertEqual([(x["symbol"],x["call_line"]) for x in c],[("run",2)])
    def test_module(self):
        f=fs(**{"a.py":"import b\nb.run()","b.py":"def run(): pass"})
        c,_=candidates(f,imports(f)[0]);self.assertEqual(c[0]["symbol"],"run")
if __name__=="__main__":unittest.main()
