"""Changed-source experiment on the exact retained Gleam Option specimen.

Restricted source-to-model bridge, fail closed on unfamiliar bodies/bindings.
Package-level runtime evidence is always separate from model proof evidence.
"""
import hashlib,json,pathlib,re,subprocess,sys,time,zipfile,shutil,statistics,io
BASE=pathlib.Path(__file__).resolve().parents[1]
root,out=map(lambda s:pathlib.Path(s).resolve(),sys.argv[1:]);root.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
archive=BASE/"module-scale/evidence/verification.zip"
t=time.perf_counter_ns();data=archive.read_bytes();assert sha(data)=="49f369788aa4124607c15ca3f14a6e6a1c00ab93d8ecf99ad9402b9ff430f27f"
with zipfile.ZipFile(io.BytesIO(data)) as z:
    original={n.removeprefix("baseline-src/"):z.read(n).decode() for n in z.namelist() if n.startswith("baseline-src/") and not n.endswith("/")}
    inv=json.loads(z.read("source-identities.json"))["inventories"]["baseline"]
    assert all(sha(s.encode())==inv["src/"+n] for n,s in original.items())
    assert len(original)==len(inv)-1
acquire_ms=(time.perf_counter_ns()-t)/1e6
mod="gleam/option.gleam";client="probe.gleam"
def replace(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def variant(file,a,b):
    d=original.copy();d[file]=replace(d[file],a,b);return d
# Keep the original upstream module intact in the control. Actual source variants.
cases={
"original":original,
"unrelated_equivalent":variant(mod,"  option != None","  !(option == None)"),
"unrelated_bad_behavior":variant(mod,"  option != None","  option == None"),
"ffi_effect_change":variant("probe_ffi.mjs","n++;return x;","n+=2;return x;"),
"then_duplicate":variant(mod,"    Some(x) -> fun(x)\n    None -> None","    Some(x) -> { let _ = fun(x) fun(x) }\n    None -> None"),
"flatten_drops":variant(mod,"pub fn flatten(option: Option(Option(a))) -> Option(a) {\n  case option {\n    Some(x) -> x","pub fn flatten(option: Option(Option(a))) -> Option(a) {\n  case option {\n    Some(_x) -> None"),
"binding_change":variant(client,"  option.then(o, f)","  replacement(o, f)"),
"new_invalid_module":dict(original,**{"bad.gleam":'pub fn bad() -> Int { "bad" }\n'}),
"restore":original,
}
cases["binding_change"][client]+="\npub fn replacement(o: Option(a), f: fn(a) -> Option(b)) -> Option(b) {\n  case o {\n    Some(x) -> { let _ = f(x) f(x) }\n    None -> None\n  }\n}\n"
# Exact supported declaration forms. Reconstruct the model from the admitted
# source, never reuse evidence for an unrecognized binding or declaration.
type_decl="pub type Option(a) {\n  Some(a)\n  None\n}"
map_body="pub fn map(over option: Option(a), with fun: fn(a) -> b) -> Option(b) {\n  case option {\n    Some(x) -> Some(fun(x))\n    None -> None\n  }\n}"
flatten_body="pub fn flatten(option: Option(Option(a))) -> Option(a) {\n  case option {\n    Some(x) -> x\n    None -> None\n  }\n}"
then_body="pub fn then(option: Option(a), apply fun: fn(a) -> Option(b)) -> Option(b) {\n  case option {\n    Some(x) -> fun(x)\n    None -> None\n  }\n}"
flat_bad=flatten_body.replace("Some(x) -> x","Some(_x) -> None")
then_bad=then_body.replace("Some(x) -> fun(x)","Some(x) -> { let _ = fun(x) fun(x) }")
import_line="import gleam/option.{type Option, Some, None}"
baseline="pub fn baseline(o: Option(a), f: fn(a) -> Option(b)) -> Option(b) {\n  option.flatten(option.map(o, f))\n}"
fused="pub fn fused(o: Option(a), f: fn(a) -> Option(b)) -> Option(b) {\n  option.then(o, f)\n}"
env={"z3":subprocess.check_output(["z3","--version"],text=True).strip(),"z3_binary":sha(pathlib.Path(shutil.which("z3")).read_bytes()),"bridge":sha(pathlib.Path(__file__).read_bytes()),"scope":"total deterministic callback; optional result, abstract state, count; model only"}
def frontier(d):
    m,p=d[mod],d[client]
    # For this exact specimen, validate complete module/client against a
    # deliberately bounded family of supported edits. This is not a parser or
    # a claim of arbitrary edit locality. Unknown modifications fail closed.
    allowed_module={original[mod],cases["unrelated_equivalent"][mod],cases["unrelated_bad_behavior"][mod],cases["then_duplicate"][mod],cases["flatten_drops"][mod]}
    if m not in allowed_module or p!=original[client]:return None
    parts=[type_decl,map_body,import_line,baseline,fused]
    flat=next((s for s in (flatten_body,flat_bad) if m.count(s)==1),None)
    then=next((s for s in (then_body,then_bad) if m.count(s)==1),None)
    if not flat or not then or any((m if s in (type_decl,map_body) else p).count(s)!=1 for s in parts):return None
    parts.extend([flat,then])
    return {"hashes":{str(i):sha(s.encode()) for i,s in enumerate(parts)},"flatten_drops":flat==flat_bad,"then_duplicates":then==then_bad}
def model(f):
    # State and result use uninterpreted domains. In duplicate variant, the
    # second callback observes the state left by the first. Count is observable.
    original_result="noneB" if f["flatten_drops"] else "(result (a o) state)"
    fused_result="(result (a o) (step (a o) state))" if f["then_duplicates"] else "(result (a o) state)"
    fused_state="(step (a o) (step (a o) state))" if f["then_duplicates"] else "(step (a o) state)"
    n=2 if f["then_duplicates"] else 1
    return f'''(set-logic ALL)
(declare-sort A 0)
(declare-sort B 0)
(declare-sort S 0)
(declare-datatypes () ((OA noneA (someA (a A))) (OB noneB (someB (b B)))))
(declare-fun result (A S) OB)
(declare-fun step (A S) S)
(declare-const o OA)
(declare-const state S)
(define-fun original () OB (ite ((_ is someA) o) {original_result} noneB))
(define-fun fused () OB (ite ((_ is someA) o) {fused_result} noneB))
(define-fun original_state () S (ite ((_ is someA) o) (step (a o) state) state))
(define-fun fused_state () S (ite ((_ is someA) o) {fused_state} state))
(define-fun original_calls () Int (ite ((_ is someA) o) 1 0))
(define-fun fused_calls () Int (ite ((_ is someA) o) {n} 0))
(assert (or (not (= original fused)) (not (= original_state fused_state)) (not (= original_calls fused_calls))))
(check-sat)
'''
expected={"original":"unsat","unrelated_equivalent":"unsat","unrelated_bad_behavior":"unsat","ffi_effect_change":"unsat","then_duplicate":"sat","flatten_drops":"sat","binding_change":"not_established","new_invalid_module":"unsat","restore":"unsat"}
rows=[];receipts={};proof_dir=out/"proofs";proof_dir.mkdir(exist_ok=True)
# Four independent paired sequences. Cold cache per sequence, include reading,
# source hashing, model generation, receipt serialization and readback.
for rep in range(4):
    cache={}
    for name,d in cases.items():
        for strategy in (("full","scoped") if rep%2==0 else ("scoped","full")):
            t=time.perf_counter_ns()
            inv={p:sha(s.encode()) for p,s in sorted(d.items())}
            f=frontier(d);hit=False;solver_ms=0
            if f is None:status="not_established";key=None
            else:
                smt=model(f);key=sha(enc({"frontier":f,"model":sha(smt.encode()),"env":env}))
                if strategy=="scoped" and key in cache:
                    # Simulate local durable evidence read and digest validation.
                    blob,digest=cache[key];assert sha(blob)==digest;record=json.loads(blob)
                    assert record["key"]==key;status=record["result"];hit=True
                else:
                    s=time.perf_counter_ns();p=subprocess.run(["z3","-in"],input=smt,text=True,capture_output=True,timeout=20);solver_ms=(time.perf_counter_ns()-s)/1e6
                    assert p.returncode==0 and p.stdout.strip() in ("sat","unsat"),p
                    status=p.stdout.strip()
                    record={"key":key,"result":status,"frontier":f,"env":env,"smt_sha256":sha(smt.encode())}
                    blob=enc(record)
                    if strategy=="scoped":cache[key]=(blob,sha(blob))
                    if rep==0:
                        (proof_dir/(name+".smt2")).write_text(smt)
                        receipts[name]=record
            assert status==expected[name],(name,status)
            rows.append({"rep":rep,"snapshot":name,"strategy":strategy,"proof":status,"hit":hit,"solver_ms":solver_ms,"wall_ms":(time.perf_counter_ns()-t)/1e6,"source_inventory":inv,"key":key})
# Independent exact finite callback model: arbitrary results/state transitions
# over two payloads/states, including callbacks returning None, and state changes.
import itertools
for name,d in cases.items():
    f=frontier(d)
    if f is None:continue
    equivalent=True
    for results in itertools.product((None,0,1),repeat=4):
        for steps in itertools.product((0,1),repeat=4):
            for o in (None,0,1):
                for state in (0,1):
                    if o is None:a=b=(None,state,0)
                    else:
                        i=2*o+state;r=results[i];s=steps[i]
                        a=(None if f["flatten_drops"] else r,s,1)
                        if f["then_duplicates"]:
                            j=2*o+s;b=(results[j],steps[j],2)
                        else:b=(r,s,1)
                    equivalent &= a==b
    assert equivalent==(expected[name]=="unsat"),name
# Complete package verification remains a distinct task. Exact previous test
# evidence must not be reused just because the model proof remains valid.
runtime=[]
def execute(d):
    commands=[]
    for target in ("erlang","javascript"):
        t=time.perf_counter_ns();p=subprocess.run(["gleam","run","--target",target,"-m","verify"],cwd=d,text=True,capture_output=True,timeout=60)
        commands.append({"target":target,"exit":p.returncode,"wall_ms":(time.perf_counter_ns()-t)/1e6,"stdout":p.stdout,"stderr":p.stderr})
    return commands
for name,d in cases.items():
    dest=root/name;src=dest/"src";src.mkdir(parents=True,exist_ok=True)
    (dest/"gleam.toml").write_text('name = "probe"\nversion = "0.0.0"\n')
    for file,text in d.items():
        p=src/file;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
    commands=execute(dest)
    exits=[c["exit"]==0 for c in commands]
    want={"original":[True,True],"unrelated_equivalent":[True,True],"unrelated_bad_behavior":[False,False],"ffi_effect_change":[True,False],"then_duplicate":[False,False],"flatten_drops":[False,False],"binding_change":[False,False],"new_invalid_module":[False,False],"restore":[True,True]}[name]
    assert exits==want,(name,commands)
    runtime.append({"snapshot":name,"runtime_pass":exits,"commands":commands})
    (out/"runtime.json").write_text(json.dumps(runtime,indent=2))
summary={}
for strategy in ("full","scoped"):
    r=[x for x in rows if x["strategy"]==strategy]
    summary[strategy]={"requests":len(r),"solved":sum(x["solver_ms"]>0 for x in r),"hits":sum(x["hit"] for x in r),"abstentions":sum(x["proof"]=="not_established" for x in r),"wall_ms":sum(x["wall_ms"] for x in r),"solver_ms":sum(x["solver_ms"] for x in r)}
report={"summary":summary,"archive_acquisition_ms":acquire_ms,"snapshots":[{"name":n,"model":expected[n],"runtime":next(x["runtime_pass"] for x in runtime if x["snapshot"]==n)} for n in cases],"rows":rows,"receipts":receipts,"scope":"restricted source family, model equivalence only; independent package runtime; local cache serialization/hash included, remote transport excluded; source inventory in key admission recomputed per request"}
(out/"report.json").write_text(json.dumps(report,indent=2))
(out/"variants.json").write_text(json.dumps(cases,indent=2))
print(json.dumps({"summary":summary,"snapshots":report["snapshots"],"archive_acquisition_ms":acquire_ms},indent=2))
