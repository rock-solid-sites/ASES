import ast,collections.abc,typing,hashlib,itertools,json,os,pathlib,subprocess,sys,re
P=pathlib.Path;root=P.cwd();temp=P(os.environ["RUNNER_TEMP"])/"fp03-work";temp.mkdir()
out=P(os.environ["RUNNER_TEMP"])/"fp03-results";out.mkdir()
p=json.loads((root/"protocol03.json").read_bytes())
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
donor_names=("enthec/webappanalyzer","HTTPArchive/wappalyzer")
manifest=[]
def blob_read(repo,path):
 d=repos[repo];rev=p["pins"][repo];raw=cmd("git","show",rev+":"+path,cwd=d);blob=cmd("git","rev-parse",rev+":"+path,cwd=d).decode().strip()
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob
 manifest.append({"repo":repo,"revision":rev,"path":path,"blob":blob,"sha256":sha(raw)})
 return raw,manifest[-1]
donors={}
for repo in donor_names:
 records={}
 for ch in "abcdefghijklmnopqrstuvwxyz_":
  path="src/technologies/"+ch+".json";raw,identity=blob_read(repo,path)
  for name,value in json.loads(raw).items():
   assert name not in records,"duplicate exact name"
   records[name]=(value,identity)
 donors[repo]=records
def literal_headers(record):
 headers=record.get("headers",{})
 if not isinstance(headers,dict):return {}
 counts={}
 for key in headers:
  counts[key.lower()]=counts.get(key.lower(),0)+1
 result={}
 for key,pattern in headers.items():
  k=key.lower()
  if counts[k]!=1 or not re.fullmatch(r"[a-z0-9-]{1,64}",k) or not isinstance(pattern,str):continue
  # Only literal regex grammar; no arbitrary regex execution.
  body=pattern[1:] if pattern.startswith("^") else pattern
  if body.endswith("$") and not body.endswith(r"\$"):body=body[:-1]
  chars=[];i=0;ok=True
  while i<len(body):
   ch=body[i]
   if ch=="\\":
    i+=1
    if i==len(body) or body[i] not in r".-+*?()[]{}^$|\/ :_=!@#%&":ok=False;break
    chars.append(body[i])
   elif ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 _-/:=!,@#%&":
    chars.append(ch)
   else:ok=False;break
   i+=1
  if not ok or not 2<=len(chars)<=64:continue
  value="".join(chars)
  if not re.search(pattern,value,re.I):continue
  result[k]=(pattern,value,key)
 return result
A,B=[donors[x] for x in donor_names]
eligible={"conflict":[],"disjoint":[]}
for name in sorted(set(A)&set(B)):
 a,b=literal_headers(A[name][0]),literal_headers(B[name][0])
 for arm in eligible:
  hits=[]
  for ka,(pa,va,oa) in sorted(a.items()):
   for kb,(pb,vb,ob) in sorted(b.items()):
    if arm=="conflict":
     if ka!=kb or pa==pb or (re.search(pa,vb,re.I) and re.search(pb,va,re.I)):continue
    elif ka==kb:continue
    hits.append({"name":name,"A":{"key":ka,"original_key":oa,"pattern":pa,"witness":va,"source":A[name][1]},"B":{"key":kb,"original_key":ob,"pattern":pb,"witness":vb,"source":B[name][1]}})
  if hits:eligible[arm].append(hits[0])
cases=[];ds={};observations=[]
for arm in ("disjoint","conflict"):
 if not eligible[arm]:continue
 for j,c in enumerate(eligible[arm][:6]):
  cid=arm+"-"+str(j+1);c={**c,"id":cid,"arm":arm}
  x,y=c["A"],c["B"];a={"headers":{x["key"]:x["pattern"]}};b={"headers":{y["key"]:y["pattern"]}}
  ds.update({cid+"_A":a,cid+"_B":b,cid+"_AB":merge(a,b),cid+"_BA":merge(b,a)})
  if arm=="disjoint":ds[cid+"_union"]={"headers":{**a["headers"],**b["headers"]}}
  else:assert x["key"]==y["key"]
  negative=next(ch*64 for ch in "abcdefghijklmnopqrstuvwxyz0123456789" if not re.search(x["pattern"],ch*64,re.I) and not re.search(y["pattern"],ch*64,re.I))
  opts={"absent":{},"A":{x["key"]:[x["witness"]]},"B":{y["key"]:[y["witness"]]},"negative":{x["key"]:[negative],y["key"]:[negative]}}
  if arm=="disjoint":opts["both"]={x["key"]:[x["witness"]],y["key"]:[y["witness"]]}
  c["observations"]=[]
  for label,headers in opts.items():
   o={"id":cid+"-"+label,"headers":headers,"body":""};observations.append(o);c["observations"].append(o["id"])
  cases.append(c)
assert cases,"no eligible cases in either arm"
inp=out/"input.json";dump(inp,{"datasets":ds,"observations":observations})
dump(out/"cases.json",{"shared_names":len(set(A)&set(B)),"eligible_names":{k:len(v) for k,v in eligible.items()},"selected":cases})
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
 for c in cases:
  cid=c["id"];a,b=z[cid+"_A"],z[cid+"_B"];comparisons={}
  # Compare only the pair's own generated observations. Other cross-product
  # native evaluations are retained but not counted as research witnesses.
  for mode in ("AB","BA","union"):
   key=cid+"_"+mode
   if key not in z:continue
   mismatches=[]
   for oid in c["observations"]:
    expected=set(a[oid])|set(b[oid]);actual=set(z[key][oid])
    if bool(expected)!=bool(actual):
     mismatches.append({"observation":next(o for o in observations if o["id"]==oid),"A":a[oid],"B":b[oid],"actual":z[key][oid]})
   comparisons[mode]={"presence_mismatches":len(mismatches),"witnesses":mismatches}
  # Tagged evidence deliberately keeps the two native outputs separate;
  # it is a representation/projection, not a merged detector.
  tagged={oid:{donor_names[0]:a[oid],donor_names[1]:b[oid]} for oid in c["observations"]}
  assert all(set(tagged[i])==set(donor_names) for i in tagged)
  report[cid]={"arm":c["arm"],"observations":len(c["observations"]),"comparisons":comparisons,"tagged_outputs":tagged,"conflict_disposition":"reject flattened union" if c["arm"]=="conflict" else "admitted disjoint keys"}
  if c["arm"]=="disjoint":
   assert comparisons["union"]["presence_mismatches"]==0
  else:
   # Report actual behavior; no requirement that different regex engines agree with preselection.
   assert set(comparisons)=={"AB","BA"}
 results[language]=report
# Same pinned runtime manifest selection as FP02 plus all source shards and
# exact merge source (already within Python package path selection).
for name,repo in repos.items():
 if name in donor_names:continue
 ref=p["pins"][name]
 files=cmd("git","ls-tree","-r","--name-only",ref,cwd=repo).decode().splitlines()
 select=[x for x in files if (name.startswith("projectdiscovery") and (x.endswith(".go") and "/" not in x and not x.endswith("_test.go") or x in ("go.mod","go.sum"))) or (name.startswith("jakubkoje") and x.startswith("src/wappalyzer_pure/") and x.endswith(".py"))]
 for x in select:
  b,identity=blob_read(name,x);assert (repo/x).read_bytes()==b
dump(out/"manifest.json",manifest)
dump(out/"report.json",{"protocol_sha256":sha((root/"protocol03.json").read_bytes()),"input_sha256":sha(inp.read_bytes()),"cases_sha256":sha((out/"cases.json").read_bytes()),"observations":len(observations),"datasets":len(ds),"go_version":version,"python_version":sys.version,"results":results,"limits":p["scope"]})
print(json.dumps({"observations":len(observations),"datasets":len(ds),"selected":len(cases),"eligible":{k:len(v) for k,v in eligible.items()}}))
with open(os.environ["GITHUB_OUTPUT"],"a") as h:h.write("out="+str(out)+"\n")
