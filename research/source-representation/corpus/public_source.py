"""Anonymous public Git acquisition; shared with the source controller.
Source identity and allowed transport are governed by the existing CodeGraph policy.
The representation engine consumes exact Git blobs, independently of the forge.
"""
import importlib.util
import os
from pathlib import Path
import re
import subprocess
import tempfile

_spec=importlib.util.spec_from_file_location("source_policy",Path(__file__).resolve().parents[3]/".github/scripts/codegraph-source.py")
_policy=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_policy)
normalize=_policy.normalize

def git(home,*args):
    env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"HOME":str(home),
         "TMPDIR":str(home),"LANG":"C.UTF-8","GIT_CONFIG_NOSYSTEM":"1",
         "GIT_CONFIG_GLOBAL":"/dev/null","GIT_TERMINAL_PROMPT":"0","GIT_ASKPASS":"/bin/false"}
    return subprocess.check_output(["git","-c","credential.helper=","-c","http.extraHeader=",
        "-c","http.followRedirects=false","-c","protocol.allow=never","-c","protocol.https.allow=always",
        "-c","core.hooksPath=/dev/null",*map(str,args)],env=env,timeout=120)

def resolve_head(repo):
    with tempfile.TemporaryDirectory(prefix="source-head-") as home:
        rows=git(home,"ls-remote","--exit-code",_policy.resolve(repo),"HEAD").decode().splitlines()
        found=[row.split("\t")[0] for row in rows if row.endswith("\tHEAD")]
        if len(found)!=1 or not re.fullmatch(r"[0-9a-f]{40}",found[0]):
            raise ValueError("missing, ambiguous or unsupported HEAD object")
        return found[0]

def fetch_exact(repo,rev,root):
    if not re.fullmatch(r"[0-9a-f]{40}",rev):raise ValueError("full SHA-1 commit required")
    with tempfile.TemporaryDirectory(prefix="source-fetch-") as home:
        url=_policy.resolve(repo)
        git(home,"init","-q","--bare","--object-format=sha1",root)
        git(home,"-C",root,"fetch","--depth=1","--no-tags",url,rev)
        for ref in ("FETCH_HEAD","FETCH_HEAD^{commit}"):
            if git(home,"-C",root,"rev-parse","--verify",ref).decode().strip()!=rev:
                raise ValueError("fetched object is not requested commit")
