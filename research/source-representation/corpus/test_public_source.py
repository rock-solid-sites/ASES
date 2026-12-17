import unittest
from pathlib import Path
from unittest.mock import patch
import public_source as s
SHA="a"*40
class Acquisition(unittest.TestCase):
    def test_identity(self):
        for source,want in [
            ("a/b","a/b"),("https://github.com/a/b.git","a/b"),
            ("https://gitlab.com/a/b/c.git","https://gitlab.com/a/b/c"),
            ("https://codeberg.org/a/b","https://codeberg.org/a/b"),
            ("https://git.sr.ht/~a/b","https://git.sr.ht/~a/b"),
            ("https://knot1.tangled.sh/did:plc:abc","https://tangled.org/did:plc:abc")]:
            self.assertEqual(s.normalize(source)[0],want)
    def test_denials(self):
        for source in ["file:///etc/passwd","https://127.0.0.1/a/b","https://u@github.com/a/b",
                       "https://github.com/a/../b","https://github.com/a/b?secret=x","https://unknown.example/a/b"]:
            with self.subTest(source=source),self.assertRaises(ValueError):s.normalize(source)
    @patch.object(s._policy,"resolve",return_value="https://gitlab.com/a/b")
    @patch.object(s,"git")
    def test_exact(self,git,_):
        git.side_effect=[b"",b"",SHA.encode()+b"\n",SHA.encode()+b"\n"]
        s.fetch_exact("https://gitlab.com/a/b",SHA,Path("dummy"))
        self.assertEqual(git.call_args_list[1].args[-2:],("https://gitlab.com/a/b",SHA))
    @patch.object(s._policy,"resolve",return_value="https://gitlab.com/a/b")
    @patch.object(s,"git")
    def test_mismatch(self,git,_):
        git.side_effect=[b"",b"",b"b"*40]
        with self.assertRaises(ValueError):s.fetch_exact("https://gitlab.com/a/b",SHA,Path("dummy"))
    @patch.object(s._policy,"resolve",return_value="https://gitlab.com/a/b")
    @patch.object(s,"git",return_value=SHA.encode()+b"\tHEAD\n")
    def test_head(self,git,_):self.assertEqual(s.resolve_head("https://gitlab.com/a/b"),SHA)
    @patch.object(s.subprocess,"check_output",return_value=b"")
    def test_no_credentials(self,call):
        s.git("/tmp/isolated","ls-remote","https://gitlab.com/a/b","HEAD")
        argv=call.call_args.args[0]; env=call.call_args.kwargs["env"]
        for flag in ["credential.helper=","http.followRedirects=false","protocol.allow=never","protocol.https.allow=always"]:self.assertIn(flag,argv)
        self.assertNotIn("GH_TOKEN",env);self.assertNotIn("GITLAB_TOKEN",env)
if __name__=="__main__":unittest.main()
