import ast,collections.abc,typing,hashlib,itertools,json,os,pathlib,subprocess,sys
P=pathlib.Path;root=P.cwd();temp=P(os.environ["RUNNER_TEMP"])/"fp02-work";temp.mkdir()
out=P(os.environ["RUNNER_TEMP"])/"fp02-results";out.mkdir()
p=json.loads((root/"protocol02.json").read_bytes())
def cmd(*a,cwd=None,env=None):return subprocess.check_output(list(a),cwd=cwd,env=env)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(path,z):path.write_text(json.dumps(z,indent=2,sort_keys=True)+"\n")
repos={}
for name,ref in p["pins"].items():
 d=temp/name.replace("/","__");d.mkdir()
 cmd("git","init","-q",cwd=d)
 cmd("git","-c","core.hooksPath=/dev/null","-c","protocol.file.allow=never","fetch","--no-tags","--depth=1","https://github.com/"+name+".git",ref,cwd=d)
 assert cmd("git","rev-parse","FETCH_HEAD",cwd=d).decode().strip()==ref
 # Checkout exact public code in disposable CI, no credentials in the repository.
 cmd("git","-c","core.hooksPath=/dev/null","checkout","-q","--detach",ref,cwd=d)
 repos[name]=d
g= repos["projectdiscovery/wappalyzergo"];py=repos["jakubkoje/wappalyzerpy"]
# Use original recursive merge AST only, from immutable pinned donor implementation.
source=cmd("git","show","HEAD:src/wappalyzer_pure/sync_data.py",cwd=py)
nodes=[n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=="_merge_normalized_value"];assert len(nodes)==1
ns={"Mapping":collections.abc.Mapping,"cast":typing.cast,"json":json}
exec(compile(ast.Module(body=nodes,type_ignores=[]),"pinned-merge","exec"),ns);merge=ns["_merge_normalized_value"]
f=p["fixtures"];ds=dict(f)
def compatible_union(a,b):
 # Conservative fixture-only admission: no overlapping header keys, only supported channels.
 assert set(a)|set(b)<={"headers","html"}
 assert not (set(a.get("headers",{}))&set(b.get("headers",{})))
 d={"headers":{**a.get("headers",{}),**b.get("headers",{})},"html":list(dict.fromkeys(a.get("html",[])+b.get("html",[])))}
 return {k:v for k,v in d.items() if v}
for label in ("compatible","conflict","version"):
 a,b=f[label+"_A"],f[label+"_B"]
 ds[label+"_replace_AB"]=b;ds[label+"_replace_BA"]=a
 ds[label+"_recursive_AB"]=merge(a,b);ds[label+"_recursive_BA"]=merge(b,a)
 if label!="conflict":ds[label+"_union"]=compatible_union(a,b)
try:compatible_union(f["conflict_A"],f["conflict_B"])
except AssertionError:pass
else:raise AssertionError("conflict admitted")
observations=[]
for i,(a,b,m,body) in enumerate(itertools.product((None,"yes","no"),(None,"yes","no"),(None,"a","b","ABC","123"),("","alpha-marker","beta-marker","alpha-marker beta-marker"))):
 headers={k:[v] for k,v in (("x-a",a),("x-b",b),("x-mode",m)) if v is not None}
 observations.append({"id":str(i),"headers":headers,"body":body})
assert len(observations)==180
inp=out/"input.json";dump(inp,{"datasets":ds,"observations":observations})
# Exact runtime package, Go module checksums from pinned go.sum; use normal public module resolution.
env={k:v for k,v in os.environ.items() if k not in ("GH_TOKEN","GITHUB_TOKEN")}
env.update(GOTOOLCHAIN="local",GOWORK="off",GOFLAGS="-mod=readonly")
# Find highest installed Go version compatible with pinned go.mod, avoid unpinned toolchain download.
go=cmd("which","go").decode().strip()
candidates=[str(x) for x in P("/opt/hostedtoolcache/go").glob("*/x64/bin/go")]
for c in sorted(candidates,key=lambda x:tuple(int(y) for y in P(x).parents[2].name.split(".") if y.isdigit()),reverse=True):
 if cmd(c,"version",env=env).decode().split()[2].startswith("go1.26"):go=c;break
version=cmd(go,"version",env=env).decode().strip()
assert version.split()[2].startswith("go1.26"),version
d=g/"cmd"/"fp02-native";d.mkdir();(d/"main.go").write_bytes((root/"native_detector.go").read_bytes())
(out/"go-module-verify.log").write_bytes(cmd(go,"mod","download",cwd=g,env=env)+cmd(go,"mod","verify",cwd=g,env=env))
(out/"go-run.log").write_bytes(cmd(go,"run","./cmd/fp02-native",str(inp),str(out/"go.json"),cwd=g,env=env))
env["PYTHONPATH"]=str(py/"src");env["PYTHONDONTWRITEBYTECODE"]="1"
(out/"python-run.log").write_bytes(cmd(sys.executable,str(root/"native_detector.py"),str(inp),str(out/"python.json"),cwd=py,env=env))
results={}
for language in ("go","python"):
 z=json.loads((out/(language+".json")).read_bytes())
 assert set(z)==set(ds) and all(set(v)=={o["id"] for o in observations} for v in z.values())
 report={}
 for label in ("compatible","conflict","version"):
  a,b=z[label+"_A"],z[label+"_B"];comparisons={}
  for name in [k for k in ds if k.startswith(label+"_") and k not in (label+"_A",label+"_B")]:
   presence=[];raw=[]
   for o in observations:
    i=o["id"];expected=set(a[i])|set(b[i]);actual=set(z[name][i])
    if bool(expected)!=bool(actual):presence.append({"observation":o,"A":a[i],"B":b[i],"actual":z[name][i]})
    if expected!=actual:raw.append({"observation":o,"A":a[i],"B":b[i],"actual":z[name][i]})
   comparisons[name]={"presence_mismatches":len(presence),"raw_output_mismatches":len(raw),"first_presence":presence[0] if presence else None,"first_raw":raw[0] if raw else None}
  report[label]=comparisons
 # Explicit donor-preserving result, not flattened confidence semantics.
 both_versions=[{"observation":o,"A":a,"B":b} for o in observations if (a:=z["version_A"][o["id"]]) and (b:=z["version_B"][o["id"]]) and set(a)!=set(b)]
 report["version_conflicts"]={"count":len(both_versions),"first":both_versions[0] if both_versions else None}
 report["regex"]={m:{"raw":z["escape_raw"][next(o["id"] for o in observations if o["headers"]=={"x-mode":[m]} and not o["body"])],"lower":z["escape_lower"][next(o["id"] for o in observations if o["headers"]=={"x-mode":[m]} and not o["body"])]} for m in ("ABC","123")}
 results[language]=report
 # Frozen falsification gates, not fitted to output.
 assert report["compatible"]["compatible_union"]["presence_mismatches"]==0
 assert report["compatible"]["compatible_replace_AB"]["presence_mismatches"]>0 and report["compatible"]["compatible_replace_BA"]["presence_mismatches"]>0
 assert report["conflict"]["conflict_recursive_AB"]["presence_mismatches"]>0 and report["conflict"]["conflict_recursive_BA"]["presence_mismatches"]>0
 assert bool(report["regex"]["ABC"]["raw"]) and not report["regex"]["ABC"]["lower"] and not report["regex"]["123"]["raw"] and bool(report["regex"]["123"]["lower"])
 assert report["version_conflicts"]["count"]>0 and report["version"]["version_union"]["raw_output_mismatches"]>0
manifest=[]
for name,repo in repos.items():
 ref=p["pins"][name]
 files=cmd("git","ls-tree","-r","--name-only",ref,cwd=repo).decode().splitlines()
 select=[x for x in files if (name.startswith("projectdiscovery") and (x.endswith(".go") and "/" not in x and not x.endswith("_test.go") or x in ("go.mod","go.sum"))) or (name.startswith("jakubkoje") and x.startswith("src/wappalyzer_pure/") and x.endswith(".py"))]
 for x in select:
  b=cmd("git","show",ref+":"+x,cwd=repo);blob=cmd("git","rev-parse",ref+":"+x,cwd=repo).decode().strip()
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==blob and (repo/x).read_bytes()==b
  manifest.append({"repo":name,"revision":ref,"path":x,"blob":blob,"sha256":sha(b)})
dump(out/"manifest.json",manifest)
dump(out/"report.json",{"protocol_sha256":sha((root/"protocol02.json").read_bytes()),"input_sha256":sha(inp.read_bytes()),"observations":len(observations),"datasets":len(ds),"go_version":version,"python_version":sys.version,"results":results,"limits":"Full native passive entrypoints on synthetic fixture datasets only. No browser, real site, confidence/relationship equivalence, full donor dataset or TypeScript detector claim."})
print(json.dumps({"observations":len(observations),"datasets":len(ds),"summary":results}))
with open(os.environ["GITHUB_OUTPUT"],"a") as h:h.write("out="+str(out)+"\n")
