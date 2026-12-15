import unittest
from structural_locality import imports
class TestLocality(unittest.TestCase):
    def test_python(self):
        fs={"app/main.py":{"lines":["from service import run","run()"]},"app/service.py":{"lines":["def run():","    pass"]}}
        e,c=imports(fs);self.assertEqual(len(e),1);self.assertEqual(e[0]["to"],"app/service.py");self.assertEqual(e[0]["references"],[2])
    def test_ambiguous(self):
        fs={"a/main.py":{"lines":["from service import run"]},"a/service.py":{"lines":[]},"b/service.py":{"lines":[]}}
        e,c=imports(fs);self.assertEqual(e,[]);self.assertEqual(c["ambiguous"],1)
    def test_relative(self):
        fs={"src/pkg/a.py":{"lines":["from .b import f","f()"]},"src/pkg/b.py":{"lines":["def f(): pass"]}}
        e,c=imports(fs);self.assertEqual(e[0]["to"],"src/pkg/b.py")
    def test_ts(self):
        fs={"tsconfig.json":{"lines":['{"compilerOptions":{"paths":{"@/*":["./*"]}}}']},"a.ts":{"lines":['import { run } from "@/lib/b";',"run();"]},"lib/b.ts":{"lines":[]}}
        e,c=imports(fs);self.assertEqual(e[0]["to"],"lib/b.ts")
        del fs["tsconfig.json"];self.assertEqual(imports(fs)[0],[])
if __name__=="__main__":unittest.main()
