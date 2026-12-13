"""Follow-up to measured differential experiment; preserve old literal case and its discrepancy."""
import ast,hashlib,json,os,pathlib,re,shutil,statistics,subprocess,sys,time,zipfile
BASE=pathlib.Path(__file__).resolve().parents[1]
OUT=pathlib.Path(sys.argv[1]).resolve();OUT.mkdir(parents=True,exist_ok=True)
ROOT=pathlib.Path(sys.argv[2]).resolve();ROOT.mkdir(parents=True,exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
previous=BASE/"composition/evidence/differential-first.zip"
assert sha(previous.read_bytes())=="53005b01b9494eab919ad08e5e62a0a72abef13743f77b43a3d15ed6a55c4b96"
with zipfile.ZipFile(previous) as z:
    prior_rows=json.loads(z.read("rows.json"))
    prior_raw=json.loads(z.read("raw.json"))
# Recover the actual prior source fixtures from the versioned instrument, not a new approximation.
tree=ast.parse((BASE/"composition/benchmark.py").read_text())
assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="CASES" for t in n.targets))
cases=ast.literal_eval(assignment.value)
cases["nonexhaustive"]=(*cases["nonexhaustive"][:3],(True,True)) # literal, not a free Boolean
cases["nonexhaustive_parameter"]=("pub fn choose(x: Bool) -> Int { case x { True -> 1 } }\npub fn main() { choose(True) }\n",None,None,(False,False))
archive=BASE/"evidence/glimpse.zip"
assert sha(archive.read_bytes())=="817e922a79af021d8004315f50d47f9f0c25561ede06e9616833a9fdb1684e7d"
runner=ROOT/"runner";(runner/"src").mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archive) as z:
    for n in ("gleam.toml","src/runner.gleam","src/runner_ffi.erl"):
        (runner/n).write_bytes(z.read("glimpse-runner/"+n))
    (runner/"manifest.toml").write_bytes(z.read("glimpse-manifest.toml"))
def run(args,cwd,env=None):
    t=time.perf_counter_ns()
    p=subprocess.run(["/usr/bin/time","-f","METRIC %e %M",*args],cwd=cwd,env=env,text=True,capture_output=True,timeout=60)
    wall=(time.perf_counter_ns()-t)/1e6
    m=[s for s in p.stderr.splitlines() if s.startswith("METRIC ")]
    assert len(m)==1
    return {"exit":p.returncode,"wall_ms":wall,"peak_rss_kib":int(m[0].split()[2]),"stdout":p.stdout,"stderr":p.stderr}
# Keep detailed diagnostics for the mismatch controls. Use the same exact loaded runner,
# direct invocation removes the Gleam CLI wrapper, not the BEAM startup.
setup=run(["gleam","build"],runner);assert setup["exit"]==0,setup
paths=[str(p) for p in sorted((runner/"build/dev/erlang").glob("*/ebin"))]
assert paths
direct=["erl","-noshell","-pa",*paths,"-eval","runner:main(), halt(0)."]
env_id={"gleam":subprocess.check_output(["gleam","--version"],text=True).strip(),"compiler_binary":sha(pathlib.Path(shutil.which("gleam")).read_bytes()),"otp":subprocess.check_output(["erl","-noshell","-eval",'io:format("~s",[erlang:system_info(otp_release)]),halt().'],text=True).strip(),"runner_manifest":sha((runner/"manifest.toml").read_bytes()),"runner_source":sha((runner/"src/runner.gleam").read_bytes())}
roots={}
for name,(main,helper,orphan,expected) in cases.items():
    root=ROOT/"cases"/name;(root/"src").mkdir(parents=True,exist_ok=True)
    (root/"gleam.toml").write_text('name = "fixture"\nversion = "0.0.0"\n')
    for fname,text in (("fixture.gleam",main),("helper.gleam",helper),("orphan.gleam",orphan)):
        if text is not None:(root/"src"/fname).write_text(text)
    roots[name]=root
def fingerprint(root):
    inv={str(p.relative_to(root)):sha(p.read_bytes()) for p in [root/"gleam.toml",*sorted((root/"src").glob("*.gleam"))]}
    return sha(json.dumps({"env":env_id,"inventory":inv,"scope":"whole-package-type-acceptance-erlang-javascript-v1"},sort_keys=True).encode())
def full(root):
    rs=[]
    for target in ("erlang","javascript"):
        shutil.rmtree(root/"build",ignore_errors=True)
        rs.append(run(["gleam","check","--target",target],root))
    return [r["exit"]==0 for r in rs],rs
def glimpse(root):
    r=run(direct,runner,dict(os.environ,FIXTURE_ROOT=str(root/"src")))
    lines=r["stdout"].splitlines()
    assert r["exit"]==0,r
    if "LOAD_ERROR" in lines:return [False,False],r
    assert any(x in lines for x in ("ERLANG_OK","ERLANG_ERROR")) and any(x in lines for x in ("JS_OK","JS_ERROR")),r
    return ["ERLANG_OK" in lines,"JS_OK" in lines],r
rows=[];raw=[];cache={}
# Paired full and compiler-only reuse measurements, alternating execution order.
for rep in range(2):
    for name,root in roots.items():
        for strategy in (("full","compiler_reuse") if rep==0 else ("compiler_reuse","full")):
            t=time.perf_counter_ns(); key=fingerprint(root); hit=False; commands=[]
            if strategy=="compiler_reuse" and key in cache:result=cache[key];hit=True
            else:
                result,commands=full(root)
                if strategy=="compiler_reuse":cache[key]=result
            wall=(time.perf_counter_ns()-t)/1e6
            assert result==list(cases[name][3]),(name,result,commands)
            rows.append({"case":name,"rep":rep,"strategy":strategy,"result":result,"cache_hit":hit,"wall_ms":wall,"peak_child_rss_kib":max((r["peak_rss_kib"] for r in commands),default=0)})
            raw.append({"case":name,"rep":rep,"strategy":strategy,"commands":commands})
        # Direct Glimpse once per case; detailed native dump retained.
        if rep==0:
            result,r=glimpse(root)
            rows.append({"case":name,"rep":rep,"strategy":"glimpse_direct","result":result,"cache_hit":False,"wall_ms":r["wall_ms"],"peak_child_rss_kib":r["peak_rss_kib"]})
            raw.append({"case":name,"rep":rep,"strategy":"glimpse_direct","commands":[r]})
# Scope change test: adding an invalid orphan invalidates a previously valid cache entry.
root=roots["higher_order"];old=fingerprint(root); p=root/"src/new_orphan.gleam";p.write_text('pub fn bad() -> Int { "bad" }\n')
new=fingerprint(root);assert new!=old and new not in cache
mutated,mutraw=full(root);assert mutated==[False,False]
p.unlink();assert fingerprint(root)==old
raw.append({"case":"added_orphan_control","commands":mutraw})
first_oracle={(r["case"],r["rep"]):r["result"] for r in prior_rows if r["strategy"]=="full"}
first={}
for s in ("full","glimpse","composed","composed_reuse"):
    subset=[r for r in prior_rows if r["strategy"]==s]
    first[s]={"tasks":len(subset),"oracle_agreement":sum(r["result"]==first_oracle[(r["case"],r["rep"])] for r in subset),"total_wall_ms":sum(r["wall_ms"] for r in subset),"peak_child_rss_kib":max(r["peak_child_rss_kib"] for r in subset)}
summary={}
for s in ("full","compiler_reuse","glimpse_direct"):
    subset=[r for r in rows if r["strategy"]==s]
    summary[s]={"tasks":len(subset),"correct":sum(r["result"]==list(cases[r["case"]][3]) for r in subset),"total_wall_ms":sum(r["wall_ms"] for r in subset),"median_ms":statistics.median(r["wall_ms"] for r in subset),"peak_child_rss_kib":max(r["peak_child_rss_kib"] for r in subset),"hits":sum(r["cache_hit"] for r in subset)}
disagreements=[r for r in rows if r["strategy"]=="glimpse_direct" and r["result"]!=list(cases[r["case"]][3])]
report={"original_reclassified_against_compiler":first,"followup":summary,"disagreements":disagreements,"true_nonexhaustive":[r for r in rows if r["case"]=="nonexhaustive_parameter"],"scope_mutation_rejected":True,"setup_wall_ms":setup["wall_ms"],"env":env_id,"limitations":["direct runner emits full detailed diagnostics unlike first runner; timing not apples-to-apples CLI overhead isolation","exact in-memory cache; no persistent cache transfer cost","small dependency-free corpus","compiler is package acceptance oracle, not universal semantics"]}
(OUT/"summary.json").write_text(json.dumps(report,indent=2))
(OUT/"raw.json").write_text(json.dumps(raw,indent=2))
(OUT/"rows.json").write_text(json.dumps(rows,indent=2))
(OUT/"cases.json").write_text(json.dumps(cases,indent=2))
(OUT/"runner-setup.json").write_text(json.dumps(setup,indent=2))
print(json.dumps(report,indent=2))
