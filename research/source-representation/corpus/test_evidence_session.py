import copy,unittest
from evidence_session import EvidenceSession,validate
class TestEvidence(unittest.TestCase):
    def setUp(self):
        self.files={"a.py":{"sha256":"a","lines":["a","b","c","d","e"]},"b.py":{"sha256":"b","lines":["x","y"]}}
        self.packet={"repository":"x/y","revision":"r","source":[{"path":"a.py","sha256":"a","total_lines":5,"complete":False,"spans":[{"start":1,"end":1,"text":"a"},{"start":3,"end":3,"text":"c"}]}],"omitted_candidates":["b.py"]}
        self.store={"repository":"x/y","revision":"r","files":self.files}
    def ans(self,p="a.py",a=1,b=1,q="a"):return {"claims":[{"text":"claim","kind":"observed","citations":[{"path":p,"start":a,"end":b,"quote":q}]}],"missing":[],"requests":[]}
    def test_valid(self):self.assertTrue(validate(self.ans(),self.packet)["valid"])
    def test_gap(self):self.assertFalse(validate(self.ans(a=1,b=3,q="a\nb\nc"),self.packet)["valid"])
    def test_wrong_quote(self):self.assertFalse(validate(self.ans(q="z"),self.packet)["valid"])
    def test_unread(self):self.assertFalse(validate(self.ans("b.py",1,1,"x"),self.packet)["valid"])
    def test_bool(self):self.assertFalse(validate(self.ans(a=True),self.packet)["valid"])
    def test_expand(self):
        s=EvidenceSession(self.packet,self.store);s.expand([{"path":"a.py","start":2,"end":2}]);self.assertTrue(validate(self.ans(a=1,b=3,q="a\nb\nc"),s.packet)["valid"])
    def test_new_file(self):
        s=EvidenceSession(self.packet,self.store);s.expand([{"path":"b.py","start":1,"end":2}]);self.assertTrue(validate(self.ans("b.py",1,2,"x\ny"),s.packet)["valid"])
    def test_escape(self):
        s=EvidenceSession(self.packet,self.store);self.assertRaises(ValueError,s.expand,[{"path":"../a.py","start":1,"end":1}])
    def test_budget(self):
        s=EvidenceSession(self.packet,self.store,max_bytes=1);self.assertRaises(ValueError,s.expand,[{"path":"a.py","start":2,"end":2}])
    def test_scope(self):
        s=copy.deepcopy(self.store);s["revision"]="other";self.assertRaises(ValueError,EvidenceSession,self.packet,s)
    def test_atomic(self):
        s=EvidenceSession(self.packet,self.store)
        self.assertRaises(ValueError,s.expand,[{"path":"a.py","start":2,"end":2},{"path":"../a.py","start":1,"end":1}])
        self.assertEqual(s.packet,self.packet);self.assertEqual(s.requests,4)
    def test_duplicate(self):
        s=EvidenceSession(self.packet,self.store);self.assertEqual(s.expand([{"path":"a.py","start":1,"end":1}])[0]["bytes"],0)
    def test_count(self):
        s=EvidenceSession(self.packet,self.store,max_requests=1);s.expand([{"path":"a.py","start":1,"end":1}]);self.assertRaises(ValueError,s.expand,[{"path":"a.py","start":2,"end":2}])
if __name__=="__main__":unittest.main()
