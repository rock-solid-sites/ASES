import copy,json,unittest
from discovery_session import DiscoverySession,assess,resolve,selected,render
from fusion import encode
class TestDiscovery(unittest.TestCase):
    def setUp(self):
        files={"old.py":{"sha256":"x","lines":["def other():","    return None","gap","end"]},"server/main.py":{"sha256":"y","lines":["from fastapi import FastAPI","def validate_token(credentials):","    if credentials != BEARER_TOKEN:","        raise HTTPException(401)","app = FastAPI(dependencies=[validate_token])"]},"docs/readme.md":{"sha256":"z","lines":["HTTP bearer token authentication"]}}
        self.store={"repository":"a/b","revision":"r","files":files}
        self.packet={"repository":"a/b","revision":"r","question":"auth","source":[{"path":"old.py","sha256":"x","total_lines":4,"complete":False,"spans":[{"start":1,"end":2,"text":"def other():\n    return None"},{"start":4,"end":4,"text":"end"}]}],"omitted_candidates":[]}
    def new(self,**kw):return DiscoverySession(self.packet,self.store,**kw)
    def test_new_file(self):
        s=self.new();assert "server/main.py" not in s.ids.values();s.search(["validate HTTP bearer token credentials"]);assert "server/main.py" in selected(s.packet);assert s.ids["f1"]=="old.py"
    def test_ref_subrange(self):
        s=self.new();self.assertEqual(resolve("f1:2",s)["quote"],"    return None")
    def test_gap(self):self.assertIsNone(resolve("f1:2-4",self.new()))
    def test_unknown(self):self.assertIsNone(resolve("f2:1",self.new()))
    def test_budget(self):
        s=self.new(max_delta=1);before=encode(s.packet);s.search(["bearer token"]);self.assertEqual(encode(s.packet),before)
    def test_packet_cap(self):
        s=self.new(max_packet=len(encode(self.packet)));before=encode(s.packet);s.search(["bearer token"]);self.assertEqual(encode(s.packet),before)
    def test_duplicate(self):
        s=self.new();self.assertRaises(ValueError,s.search,["bearer token","BEARER TOKEN"]);self.assertEqual(s.queries,2)
    def test_query_cap(self):
        s=self.new(max_queries=1);s.search(["bearer token"]);self.assertRaises(ValueError,s.search,["token"])
    def test_bad_query(self):
        s=self.new();self.assertRaises(ValueError,s.search,["token",42]);self.assertEqual(s.queries,2)
    def test_scope(self):
        store=copy.deepcopy(self.store);store["revision"]="other";self.assertRaises(ValueError,DiscoverySession,self.packet,store)
    def test_valid_claim(self):
        s=self.new();obj={"claims":[{"text":"claim","kind":"observed","refs":["f1:1-2"]}],"missing":[],"search":[]};self.assertTrue(assess(obj,s,False)["valid"])
    def test_bad_search(self):
        s=self.new();obj={"claims":[],"missing":[],"search":["token"]};self.assertFalse(assess(obj,s,False)["search_valid"])
    def test_empty_claims(self):
        s=self.new();self.assertFalse(assess({"claims":[],"missing":[],"search":[]},s,False)["valid"])
if __name__=="__main__":unittest.main()
