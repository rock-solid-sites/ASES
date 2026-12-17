import unittest,hashlib,copy
from expansion import expand,coverage,declaration
class Tests(unittest.TestCase):
 def setUp(self):
  lines=["# context","def foo():","    return 42","","def bar():","    return foo()"]
  f={"sha256":hashlib.sha256("\n".join(lines).encode()).hexdigest(),"lines":lines}
  self.store={"repository":"fixture","revision":"a"*40,"files":{"a.py":f,"b.py":f,"outside.py":f}}
  self.packet={"repository":"fixture","revision":"a"*40,"question":"q","scope":{"eligible_files":3},"source":[{"path":"a.py","sha256":f["sha256"],"total_lines":6,"complete":False,"spans":[{"start":2,"end":2,"text":lines[1]}]}],"omitted_candidates":["b.py"]}
 def test_delta_and_repeat(self):
  r,p=expand(self.packet,self.store,{"path":"a.py","symbol":"foo"},8192);self.assertEqual(r["added_lines"],1);self.assertEqual(r["requested_range"],[2,3])
  r2,p2=expand(p,self.store,{"path":"a.py","symbol":"foo"},8192);self.assertEqual(r2["status"],"unchanged");self.assertEqual(p,p2)
 def test_scope(self):
  for selector in ({"path":"outside.py","file":True},{"path":"../a.py","file":True},{"path":"a.py","start":0,"end":2},{"path":"a.py","symbol":"nope"}):
   with self.assertRaises(ValueError):expand(self.packet,self.store,selector,8192)
 def test_omitted(self):
  r,p=expand(self.packet,self.store,{"path":"b.py","file":True},8192);self.assertEqual(r["added_lines"],6);self.assertNotIn("b.py",p["omitted_candidates"]);self.assertEqual(coverage(p)["files"][-1]["status"],"complete")
 def test_tamper(self):
  p=copy.deepcopy(self.packet);p["source"][0]["spans"][0]["text"]="wrong"
  with self.assertRaises(AssertionError):expand(p,self.store,{"path":"a.py","file":True},8192)
 def test_go(self):
  self.assertEqual(declaration("x.go",["package x","// A type","type Thing struct {"," X int","}","func F() int {"," return 1","}"],"Thing"),(2,5))
  self.assertEqual(declaration("x.go",["package x","func F() int {"," return 1","}"],"F"),(2,4))
if __name__=="__main__":unittest.main()
