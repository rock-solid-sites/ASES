import unittest
from question_plan import admit,project,split
from fusion import hits,encode
class TestPlanner(unittest.TestCase):
    def test_admission(self):self.assertEqual(admit(["identify authentication implementation"]),["identify authentication implementation"])
    def test_invalid(self):self.assertIsNone(admit({"query":"a"}));self.assertIsNone(admit(["repeat this query","Repeat this query"]))
    def test_source_scope(self):
        f={"a.py":{"sha256":"a","lines":["def authenticate(token):","    return token == SECRET"]},"b.py":{"sha256":"b","lines":["def save(document):","    return database.insert(document)"]}}
        p,a=project(f,"authenticate and save","r/x","rev","",["authenticate token","save document insert"],4096)
        self.assertEqual(len(hits(p,[["a.py","return token == SECRET"],["b.py","return database.insert(document)"]])),2)
        self.assertLessEqual(len(encode(p)),4096)
    def test_split(self):self.assertTrue(split("How is a token validated, and how is a record saved?"))
if __name__=="__main__":unittest.main()
