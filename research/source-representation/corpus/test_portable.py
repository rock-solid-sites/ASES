import io,subprocess,tarfile,tempfile,unittest,zipfile
from pathlib import Path
import source_inputs as s
from portable_worker import project
from placement import eligible
class Admission(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)
        self.raw=b"def fixture_answer():\n    return 731942\n"
        (self.p/"fixture.py").write_bytes(self.raw)
    def tearDown(self):self.tmp.cleanup()
    def request(self):return {"id":"portable-fixture","visibility":"private","question":"What does fixture_answer return?","budget":8192}
    def test_worktree_store(self):
        store=s.tree(self.p,["fixture.py"],"fixture")
        receipt=project(store,self.request(),self.p/"result")
        restored=s.restore(self.p/"result/source-store.json",receipt["store_sha256"])
        self.assertEqual(store,restored)
        self.assertIn("731942",(self.p/"result/prompt.txt").read_text())
        with self.assertRaises(ValueError):s.restore(self.p/"result/source-store.json","0"*64)
    def test_git_objects(self):
        for fmt in ("sha1","sha256"):
            root=self.p/fmt;root.mkdir();(root/"fixture.py").write_bytes(self.raw)
            def g(*args):return subprocess.check_output(["git","-C",str(root),*args])
            g("init","-q","--object-format="+fmt);g("add","fixture.py")
            g("-c","user.name=fixture","-c","user.email=fixture@example.invalid","commit","-qm","fixture")
            rev=g("rev-parse","HEAD").decode().strip()
            store=s.git(root,rev,"fixture",["fixture.py"])
            self.assertEqual(store["files"]["fixture.py"]["sha256"],s.digest(self.raw))
            self.assertEqual(store["revision"],rev)
            with self.assertRaises(ValueError):s.git(root,"HEAD","fixture")
    def test_archives(self):
        for kind in ("zip","tar"):
            p=self.p/("good."+kind)
            if kind=="zip":
                with zipfile.ZipFile(p,"w") as z:z.writestr("fixture.py",self.raw)
            else:
                with tarfile.open(p,"w") as z:
                    e=tarfile.TarInfo("fixture.py");e.size=len(self.raw);z.addfile(e,io.BytesIO(self.raw))
            store=s.archive(p,s.digest(p.read_bytes()),"fixture")
            self.assertEqual(store["files"]["fixture.py"]["sha256"],s.digest(self.raw))
        p=self.p/"bad.zip"
        with zipfile.ZipFile(p,"w") as z:z.writestr("../fixture.py",self.raw)
        with self.assertRaises(ValueError):s.archive(p,s.digest(p.read_bytes()),"fixture")
        p=self.p/"link.tar"
        with tarfile.open(p,"w") as z:
            e=tarfile.TarInfo("link.py");e.type=tarfile.SYMTYPE;e.linkname="/etc/passwd";z.addfile(e)
        with self.assertRaises(ValueError):s.archive(p,s.digest(p.read_bytes()),"fixture")
    def test_tree_denials(self):
        (self.p/"link.py").symlink_to(self.p/"fixture.py")
        for paths in (["../fixture.py"],["link.py"],["fixture.py","fixture.py"],["missing.py"]):
            with self.assertRaises((ValueError,OSError)):s.tree(self.p,paths,"fixture")
    def test_placement(self):
        q={"visibility":"private","source_kind":"git-sha1","max_minutes":5}
        pub={"id":"github-public","qualified":True,"visibility":["public"],"funding":"public-included","source_kinds":["git-sha1"]}
        priv={"id":"gitlab-private","qualified":True,"visibility":["private","public"],"funding":"included","source_kinds":["git-sha1"],"account":"fixture","observation":{"account":"fixture","observed_at":100,"remaining_minutes":20}}
        self.assertEqual(eligible(q,[pub,priv],110)["eligible"],["gitlab-private"])
        self.assertEqual(eligible(q,[pub,priv],230)["eligible"],[])
        self.assertFalse(eligible(q,[pub,priv],110)["reservation"])
if __name__=="__main__":unittest.main()
