import copy, unittest
from validate import validate, independence_decision
def packet():
    return {"schema":"ases-semantic-relationships-v0.1","source":{"revision":"a"*40,"root":"src","target":"erlang"},"provider":{"name":"fixture","version":"1"},"coverage":{"scope":"selected call sites","complete":False,"limitations":["open callers"]},"relationships":[{"kind":"direct_call","from":"fixture:aliased/1","to":"left:value/1","status":"observed","evidence":[{"file":"fixture.gleam","start_byte":10,"end_byte":20,"method":"native_definition"}]}]}
class Tests(unittest.TestCase):
    def test_positive(self): validate(packet())
    def test_unknown(self):
        p=packet(); p["relationships"][0].update(kind="unknown_target",status="unresolved",to=None); validate(p)
    def test_reject_unknown_as_direct(self):
        p=packet(); p["relationships"][0].update(kind="direct_call",status="unresolved",to=None)
        with self.assertRaises(ValueError): validate(p)
    def test_candidate_not_verified(self):
        p=packet(); p["relationships"][0].update(kind="candidate_target",status="verified")
        with self.assertRaises(ValueError): validate(p)
    def test_effect_identity_required(self):
        p=packet(); p["relationships"][0].update(kind="effect_dependency",status="verified")
        with self.assertRaises(ValueError): validate(p)
        p["relationships"][0].update(resource="actor:a",assumptions=["same actor instance","observed order"]); validate(p)
    def test_bad_span(self):
        p=packet(); p["relationships"][0]["evidence"][0]["end_byte"]=2
        with self.assertRaises(ValueError): validate(p)
    def test_partial_requires_limit(self):
        p=packet(); p["coverage"]["limitations"]=[]
        with self.assertRaises(ValueError): validate(p)
    def test_revision_required(self):
        p=packet(); p["source"]["revision"]="main"
        with self.assertRaises(ValueError): validate(p)
    def test_no_independence_from_absence(self):
        p=packet(); p["relationships"]=[]; p["coverage"]["complete"]=True
        self.assertEqual(independence_decision(p),"not_established")
if __name__=="__main__": unittest.main()

