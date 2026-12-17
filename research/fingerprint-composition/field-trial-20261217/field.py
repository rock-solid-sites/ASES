import ast,base64,hashlib,json,os,pathlib,re,subprocess,sys,typing,collections.abc
P=pathlib.Path;root=P.cwd();out=P(os.environ["RUNNER_TEMP"])/"fp-results";out.mkdir()
work=P(os.environ["RUNNER_TEMP"])/"fp-work";work.mkdir()
protocol=json.loads((root/"protocol.json").read_bytes())
def cmd(*args,cwd=None,**kw):return subprocess.check_output(list(args),cwd=cwd,**kw)
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n")
def sha(b):return hashlib.sha256(b).hexdigest()
repos={};manifest=[]
for repo,pin in protocol["pins"].items():
 d=work/repo.replace("/","__");d.mkdir()
 cmd("git","init","-q",cwd=d)
 cmd("git","-c","core.hooksPath=/dev/null","-c","protocol.file.allow=never","fetch","--no-tags","--depth=1","https://github.com/"+repo+".git",pin,cwd=d)
 assert cmd("git","rev-parse","FETCH_HEAD",cwd=d).decode().strip()==pin
 repos[repo]=(d,pin)
def read(repo,path):
 d,pin=repos[repo];raw=cmd("git","show",pin+":"+path,cwd=d);blob=cmd("git","rev-parse",pin+":"+path,cwd=d).decode().strip()
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob
 manifest.append({"repo":repo,"revision":pin,"path":path,"blob":blob,"sha256":sha(raw),"bytes":len(raw)})
 return raw
go=read("projectdiscovery/wappalyzergo","cmd/update-fingerprints/main.go")
py=read("jakubkoje/wappalyzerpy","src/wappalyzer_pure/sync_data.py")
ts=read("Houseofmvps/opentechalyzer","src/fingerprints/external.ts")
idx=read("Houseofmvps/opentechalyzer","src/fingerprints/index.ts")
# Exact reviewed Go source; no module download, test uses loopback only.
gd=work/"go";gd.mkdir();(gd/"main.go").write_bytes(go);(gd/"main_test.go").write_bytes((root/"native_go_test.go").read_bytes());(gd/"protocol.json").write_bytes((root/"protocol.json").read_bytes())
env=dict(os.environ,GO111MODULE="off",GOTOOLCHAIN="local",GOPROXY="off",GOSUMDB="off",GOWORK="off")
env.pop("GH_TOKEN",None);env.pop("GITHUB_TOKEN",None)
log=cmd("go","test","-v",cwd=gd,env=env);(out/"go-test.log").write_bytes(log)
g=json.loads((gd/"go-result.json").read_bytes())
# Exact Python function ASTs, not imports or top-level sync/network code.
names={"_merge_normalized_value","_normalize_fingerprint","_normalize_integer_list","_normalize_string_or_list","_normalize_string_map","_normalize_meta_map","_normalize_dom","_as_string_sequence","_require_text","_coerce_int","_sort_mapping","_sort_value"}
tree=ast.parse(py);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names];assert {n.name for n in nodes}==names
scope={"Mapping":collections.abc.Mapping,"Sequence":collections.abc.Sequence,"cast":typing.cast,"json":json}
exec(compile(ast.Module(body=nodes,type_ignores=[]),"pinned-sync_data.py","exec"),scope)
norm=scope["_normalize_fingerprint"];merge=scope["_merge_normalized_value"];f=protocol["fixtures"];a,b=norm(f["A"]),norm(f["B"]);ab=merge(a,b);ba=merge(b,a)
assert set(ab["html"])==set(ba["html"])=={"^alpha$","^beta$"}
assert ab["headers"]["x-first"]==ab["headers"]["x-second"]=="^yes$" and ab["headers"]["x-mode"]=="^a$" and ba["headers"]["x-mode"]=="^b$"
assert ab["description"]=="A" and ba["description"]=="B"
escape=norm(f["escape"])["headers"]["x-mode"];assert escape=="^\\d+$" and re.search(escape,"ABC",re.I) is None and re.search(escape,"123",re.I)
p={"A_then_B":ab,"B_then_A":ba,"regex":{"before":f["escape"]["headers"]["x-mode"],"after":escape,"ABC_before":bool(re.search(f["escape"]["headers"]["x-mode"],"ABC",re.I)),"ABC_after":bool(re.search(escape,"ABC",re.I)),"123_before":bool(re.search(f["escape"]["headers"]["x-mode"],"123",re.I)),"123_after":bool(re.search(escape,"123",re.I))},"extracted_functions":[{"name":n.name,"start":n.lineno,"end":n.end_lineno} for n in nodes]}
# Full donor inventories via immutable Git objects; no dataset redistribution.
raws={};normalized={};stats={}
for repo in ("enthec/webappanalyzer","HTTPArchive/wappalyzer"):
 raw={};err={};nrm={};duplicate=[]
 for stem in "abcdefghijklmnopqrstuvwxyz_":
  data=json.loads(read(repo,"src/technologies/"+stem+".json"))
  assert isinstance(data,dict)
  for name,value in data.items():
   if name in raw:duplicate.append(name)
   raw[name]=value
 for name,value in raw.items():
  try:nrm[name]=norm(value)
  except (TypeError,ValueError,AttributeError) as e:err[type(e).__name__]=err.get(type(e).__name__,0)+1
 raws[repo]=raw;normalized[repo]=nrm
 stats[repo]={"records":len(raw),"duplicate_exact_names":len(duplicate),"normalized":len(nrm),"normalization_errors":err,"records_with_fields_omitted":sum(bool(set(raw[k])-set(nrm[k])) for k in nrm)}
A,B=list(raws);overlap=set(raws[A])&set(raws[B]);admit=set(normalized[A])&set(normalized[B]);order_diff=0;scalar_or_list_diff=0;structural_diff=0
for k in sorted(admit):
 x,y=normalized[A][k],normalized[B][k];u,v=merge(x,y),merge(y,x)
 if u!=v:order_diff+=1
 # Separate list order alone from differences that remain after recursive list sorting.
 def unordered(z):
  if isinstance(z,list):return sorted([unordered(q) for q in z],key=lambda q:json.dumps(q,sort_keys=True))
  if isinstance(z,dict):return {k:unordered(v) for k,v in z.items()}
  return z
 if unordered(u)!=unordered(v):scalar_or_list_diff+=1
 if x!=y:structural_diff+=1
inventory={"donors":stats,"raw_overlap":len(overlap),"exclusive_A":len(set(raws[A])-overlap),"exclusive_B":len(set(raws[B])-overlap),"raw_overlap_different":sum(raws[A][k]!=raws[B][k] for k in overlap),"both_normalized_overlap":len(admit),"normalized_overlap_different":structural_diff,"recursive_merge_order_different":order_diff,"differences_after_list_order_ignored":scalar_or_list_diff}
# Exact TypeScript converter module, no package install; Node 22+ strip-types.
td=work/"ts";td.mkdir();(td/"external.mts").write_bytes(ts)
node=next((str(x) for x in sorted(P("/opt/hostedtoolcache/node").glob("*/x64/bin/node"),reverse=True) if int(x.parents[2].name.split(".")[0])>=22),"node")
(td/"protocol.json").write_bytes((root/"protocol.json").read_bytes())
(td/"check.mts").write_text("""import {convertWappalyzerTech} from './external.mts';
import {readFileSync} from 'node:fs';
const p=JSON.parse(readFileSync('protocol.json','utf8')).fixtures.import;
const x=convertWappalyzerTech('Fixture',p);
if(x.headers['x-mode'].re!=='^alpha$'||JSON.stringify(x.dom)!=='["div.notice"]'||x.scriptSrc.length!==2||x.implies[0]!=='Other')throw Error('import witness failed');
console.log(JSON.stringify(x));
""")
# Exact index function, controlled dependency fixtures (not whole index module).
start=idx.index(b"export async function getFingerprints(");end=idx.index(b"/** Reset the cache",start)
(td/"index-probe.mts").write_text("type Fingerprint=any;\nlet cache:Fingerprint[]|null=null;\nconst BUILTIN_FINGERPRINTS=[{name:'Fixture',headers:{built:'yes'}}];\nconst loadExternalDatabase=async()=>[{name:'fixture',headers:{external:'yes'}}];\n"+idx[start:end].decode()+"\nconst x=await getFingerprints();if(x.length!==1||x[0].headers.external!==undefined||x[0].headers.built!=='yes')throw Error('override witness failed');console.log(JSON.stringify(x));")
ts_result=json.loads(cmd(node,"--experimental-strip-types","check.mts",cwd=td,env=env));ts_override=json.loads(cmd(node,"--experimental-strip-types","index-probe.mts",cwd=td,env=env))
dump(out/"report.json",{"protocol_sha256":sha((root/"protocol.json").read_bytes()),"go":g,"python":p,"typescript":{"converted":ts_result,"casefold_builtin_override":ts_override,"node_version":cmd(node,"--version").decode().strip(),"index_function_lines":[idx[:start].count(b"\n")+1,idx[:end].count(b"\n")]},"inventory":inventory,"limits":"Exact native composition/normalization units and synthetic case-insensitive regex witness; no full detector accuracy, no real website scan; TypeScript index dependencies controlled."})
dump(out/"manifest.json",manifest)
# Researcher Harness actual preflight against this verified experiment branch.
repo_root=root.parents[1];head=cmd("git","rev-parse","HEAD",cwd=repo_root).decode().strip()
packet={"Question":"Can independent fingerprint datasets be composed without losing detection information or changing semantics?","Outcome":"Compare native order, normalization and compatible union witnesses; distinguish tested units from full detector claims.","Stop":"Complete the frozen source and controlled witness comparison; preserve counterexamples and unknowns.","Destination":"research/fingerprint-composition/","Checkpoint":head,"SkillRevision":head,"Skills":[{"Name":"compact-prompt","Disposition":"read-apply"},{"Name":"workflow-orchestration","Disposition":"read-apply"}],"Evidence":[{"Revision":head,"Path":"research/fingerprint-composition/README.md","First":20,"Last":30,"Kind":"method","Applicability":"Historical source observations, not runtime findings."}],"Checks":"Verify immutable source blobs and controlled runtime witnesses; inspect failures, separate evidence from entailment.","Capabilities":"Existing source Console, public CI instrument receipt, citation resolution; no private execution.","Authority":"Operator commissioned bounded public experiment; no production changes or paid fallback; preparation is not authority.","Assumptions":"Controlled fixtures do not establish full engine equivalence or representative detection accuracy."}
dump(out/"harness-packet.json",packet)
(out/"harness-report.json").write_bytes(cmd("go","run","./tools/researcher-harness/console.go",".",str(out/"harness-packet.json"),cwd=repo_root,env=env))
print(json.dumps({"inventory":inventory,"go":g["regex"],"python":p["regex"],"ts":ts_result,"manifest_entries":len(manifest)}))
with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("out="+str(out)+"\n")
