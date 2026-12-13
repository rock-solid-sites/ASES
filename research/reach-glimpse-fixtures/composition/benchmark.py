"""Fresh differential fixtures and measured repeated type-validation tasks.

Task: report package-wide acceptance on both targets. Compiler is oracle, not a
proof of correctness. Glimpse is an independently evaluated import-closure
analyzer. Composition deliberately retains the full compiler check.
"""
import hashlib,json,os,pathlib,random,shutil,statistics,subprocess,sys,time,zipfile
BASE=pathlib.Path(__file__).resolve().parents[1]
OUT=pathlib.Path(sys.argv[1]).resolve(); OUT.mkdir(parents=True,exist_ok=True)
ROOT=pathlib.Path(sys.argv[2]).resolve();ROOT.mkdir(parents=True,exist_ok=True)
CASES={
"poly_recursive":("import helper\npub fn main() { #(helper.id(1), helper.id(\"s\"), helper.sum(3)) }\n","pub fn id(x: a) -> a { x }\npub fn sum(n: Int) -> Int { case n { 0 -> 0 _ -> n + sum(n - 1) } }\n",None,(True,True)),
"higher_order":("import helper\npub fn main() { helper.apply(fn(x) { x + 1 }, 3) }\n","pub fn apply(f: fn(a) -> b, x: a) -> b { f(x) }\n",None,(True,True)),
"wrong_poly":("import helper\npub fn main() { helper.same(1, \"s\") }\n","pub fn same(x: a, y: a) -> a { x }\n",None,(False,False)),
"nonexhaustive":("pub fn main() { case True { True -> 1 } }\n",None,None,(False,False)),
"target_split":("import helper\npub fn main() { helper.platform() }\n","@target(erlang)\npub fn platform() -> Int { 1 }\n@target(javascript)\npub fn platform() -> Int { \"bad\" }\n",None,(True,False)),
"unimported_bad":("pub fn main() { 1 }\n",None,"pub fn unused() -> Int { \"bad\" }\n",(False,False)),
"missing_module":("import absent\npub fn main() { absent.value() }\n",None,None,(False,False)),
"recursive_type_error":("import helper\npub fn main() { helper.sum(3) }\n","pub fn sum(n: Int) -> Int { case n { 0 -> 0 _ -> sum(\"bad\") } }\n",None,(False,False)),
}
# Reuse exact pinned Glimpse dependency lock and harness from phase 1. Reduce
# output only; no change to load/typecheck behavior.
archive=BASE/"evidence/glimpse.zip"
assert hashlib.sha256(archive.read_bytes()).hexdigest()=="817e922a79af021d8004315f50d47f9f0c25561ede06e9616833a9fdb1684e7d"
runner=ROOT/"runner";(runner/"src").mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archive) as z:
    for n in ("gleam.toml","src/runner.gleam","src/runner_ffi.erl"):
        data=z.read("glimpse-runner/"+n)
        if n=="src/runner.gleam":
            data=data.replace(b"dump(q)",b"Nil").replace(b"dump(e)",b"Nil")
        (runner/n).write_bytes(data)
    (runner/"manifest.toml").write_bytes(z.read("glimpse-manifest.toml"))
def run(args,cwd,env=None):
    # Fresh subprocess, capture wall time and peak RSS for each command.
    stamp=time.perf_counter_ns()
    p=subprocess.run(["/usr/bin/time","-f","METRIC %e %M",*args],cwd=cwd,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
    elapsed=(time.perf_counter_ns()-stamp)/1e6
    metrics=[s for s in p.stderr.splitlines() if s.startswith("METRIC ")]
    assert len(metrics)==1,(args,p.stderr)
    return {"exit":p.returncode,"wall_ms":elapsed,"peak_rss_kib":int(metrics[0].split()[2]),"stdout":p.stdout,"stderr":p.stderr}
setup=run(["gleam","build"],runner);assert setup["exit"]==0,setup
(OUT/"glimpse-setup.json").write_text(json.dumps(setup,indent=2))
# Explicit environment fingerprint, exact tool and lock identity.
environment={"gleam":subprocess.check_output(["gleam","--version"],text=True).strip(),"otp":subprocess.check_output(["erl","-noshell","-eval",'io:format("~s",[erlang:system_info(otp_release)]),halt().'],text=True).strip(),"manifest_sha256":hashlib.sha256((runner/"manifest.toml").read_bytes()).hexdigest(),"runner_sha256":hashlib.sha256((runner/"src/runner.gleam").read_bytes()).hexdigest()}
def prepare(name):
    root=ROOT/"cases"/name; (root/"src").mkdir(parents=True,exist_ok=True)
    main,helper,orphan,expected=CASES[name]
    (root/"gleam.toml").write_text('name = "fixture"\nversion = "0.0.0"\n')
    (root/"src/fixture.gleam").write_text(main)
    for fname,body in (("helper.gleam",helper),("orphan.gleam",orphan)):
        if body is not None:(root/"src"/fname).write_text(body)
    return root
def fingerprint(root):
    files={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [root/"gleam.toml",*sorted((root/"src").rglob("*.gleam"))]}
    return hashlib.sha256(json.dumps({"files":files,"environment":environment,"task":"whole-package-type-acceptance-both-targets-v1"},sort_keys=True).encode()).hexdigest()
def full(root):
    rs=[]
    for target in ("erlang","javascript"):
        shutil.rmtree(root/"build",ignore_errors=True)
        r=run(["gleam","check","--target",target],root)
        rs.append(r)
    return [r["exit"]==0 for r in rs],rs
def glimpse(root):
    env=dict(os.environ,FIXTURE_ROOT=str(root/"src"))
    r=run(["gleam","run"],runner,env)
    lines=r["stdout"].splitlines()
    if "LOAD_ERROR" in lines:result=[False,False]
    else:
        assert r["exit"]==0 and any(x in lines for x in ("ERLANG_OK","ERLANG_ERROR")) and any(x in lines for x in ("JS_OK","JS_ERROR")),r
        result=["ERLANG_OK" in lines,"JS_OK" in lines]
    return result,[r]
roots={k:prepare(k) for k in CASES}
# Test two requests per case with deterministic strategy interleaving.
# Cache only the complete authoritative result, scoped to exact fingerprint.
cache={};rows=[];raw=[]
for rep in range(2):
    for name in CASES:
        root=roots[name]; key=fingerprint(root)
        strategies=["full","glimpse","composed","composed_reuse"]
        random.Random(100+rep).shuffle(strategies)
        for strategy in strategies:
            t=time.perf_counter_ns(); hit=False; rs=[]; aux=None
            if strategy=="full":decision,rs=full(root)
            elif strategy=="glimpse":decision,rs=glimpse(root)
            elif strategy=="composed_reuse" and key in cache:
                decision=cache[key];hit=True
            else:
                aux,rs=glimpse(root)
                decision,rs2=full(root);rs+=rs2
                if strategy=="composed_reuse":cache[key]=decision
            wall=(time.perf_counter_ns()-t)/1e6
            expected=list(CASES[name][3])
            rows.append({"case":name,"rep":rep,"strategy":strategy,"result":decision,"expected":expected,"correct":decision==expected,"cache_hit":hit,"wall_ms":wall,"subprocess_wall_ms":sum(r["wall_ms"] for r in rs),"peak_child_rss_kib":max((r["peak_rss_kib"] for r in rs),default=0),"auxiliary_glimpse":aux,"fingerprint":key})
            raw.append({"case":name,"rep":rep,"strategy":strategy,"commands":rs})
    (OUT/"raw.json").write_text(json.dumps(raw,indent=2));(OUT/"rows.json").write_text(json.dumps(rows,indent=2))
# Mutation controls on cache identity; never reuse whole-package results across edits.
root=roots["higher_order"]; old=fingerprint(root);p=root/"src/helper.gleam";text=p.read_text();p.write_text(text.replace("f(x)","f(x) // edit"))
assert fingerprint(root)!=old and fingerprint(root) not in cache;p.write_text(text);assert fingerprint(root)==old
summary={}
for strategy in ("full","glimpse","composed","composed_reuse"):
    selected=[r for r in rows if r["strategy"]==strategy]
    summary[strategy]={"tasks":len(selected),"correct":sum(r["correct"] for r in selected),"target_decisions_correct":sum(sum(a==b for a,b in zip(r["result"],r["expected"])) for r in selected),"total_wall_ms":sum(r["wall_ms"] for r in selected),"median_wall_ms":statistics.median(r["wall_ms"] for r in selected),"peak_child_rss_kib":max(r["peak_child_rss_kib"] for r in selected),"cache_hits":sum(r["cache_hit"] for r in selected)}
result={"summary":summary,"environment":environment,"cache_edit_rejected":True,"setup_wall_ms":setup["wall_ms"],"limitations":["tiny corpus; no general performance claim","separate cold package build directories; shared OS caches","Glimpse runner setup excluded from request times and reported separately","composition retains compiler to cover entire package","cache memory and orchestration not included in child RSS; cache hits have no child process"]}
(OUT/"summary.json").write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
# Independently declared expectations must agree with official compiler.
assert summary["full"]["correct"]==len(CASES)*2, "oracle expectation mismatch; inspect raw results"
assert summary["composed"]["correct"]==summary["composed_reuse"]["correct"]==len(CASES)*2
