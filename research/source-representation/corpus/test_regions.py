import unittest
from region_extraction import definitions,index,project,diagnose
from fusion import encode,hits
class TestRegions(unittest.TestCase):
    def test_definition(self):
        lines=["@wrap","def outer(x):","    def inner():","        return x","    return inner()","def other():","    pass"]
        rows,kind=definitions("x.py",lines)
        self.assertEqual(kind,"python-ast");self.assertIn((0,5,"outer"),rows);self.assertIn((2,4,"inner"),rows)
    def test_unparsed(self):
        self.assertEqual(definitions("x.ts",["function x() {}"])[1],"window")
        self.assertEqual(definitions("x.py",["def !"])[1],"python-parse-failed")
    def test_projection(self):
        files={"src/a.py":{"sha256":"a","lines":["def authenticate(token):","    return token == SECRET"]},"src/b.py":{"sha256":"b","lines":["def save(document):","    return database.insert(document)"]}}
        idx=index(files,"authenticate token save document","")
        for mode in ("window","definition"):
            p,r=project(files,"authenticate token save document","a/b","r",idx,idx[0],4096,mode)
            self.assertLessEqual(len(encode(p)),4096)
            self.assertEqual(hits(p,[["src/a.py","return token == SECRET"],["src/b.py","return database.insert(document)"]]),[0,1])
    def test_loss(self):
        f={"a.py":{"lines":["a","b"],"sha256":"a"},"b.py":{"lines":["x"],"sha256":"b"}}
        p={"source":[{"path":"a.py","spans":[{"text":"a"}]}]}
        self.assertEqual([r["state"] for r in diagnose(p,[["a.py","a"],["a.py","b"],["b.py","x"]],["a.py"],f)],["covered","region-miss","candidate-miss"])
if __name__=="__main__":unittest.main()
