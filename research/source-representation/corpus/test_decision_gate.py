import unittest
from decision_gate import evaluate
class TestGate(unittest.TestCase):
    def setUp(self):
        self.p={"question":"test","repository":"a/b","revision":"r","source":[{"path":"a.py","spans":[{"start":1,"end":2,"text":"a\nb"},{"start":4,"end":4,"text":"d"}]}]}
    def facet(self,**kw):return {"facets":[{"need":"x","status":"covered","refs":["f1:1-2"],"query":"",**kw}]}
    def test_stop(self):self.assertEqual(evaluate(self.facet(),self.p)["action"],"stop")
    def test_gap(self):self.assertEqual(evaluate(self.facet(refs=["f1:2-4"]),self.p)["action"],"abstain")
    def test_search(self):self.assertEqual(evaluate(self.facet(status="missing",refs=[],query="implementation"),self.p)["action"],"search")
    def test_unknown(self):self.assertEqual(evaluate(self.facet(refs=["f2:1"]),self.p)["action"],"abstain")
    def test_empty(self):self.assertEqual(evaluate({"facets":[]},self.p)["action"],"abstain")
    def test_missing_query(self):self.assertEqual(evaluate(self.facet(status="missing",refs=[]),self.p)["action"],"abstain")
    def test_bad_status(self):self.assertEqual(evaluate(self.facet(status="certain"),self.p)["action"],"abstain")
    def test_wrong_keys(self):self.assertEqual(evaluate(self.facet(extra=True),self.p)["action"],"abstain")
if __name__=="__main__":unittest.main()
