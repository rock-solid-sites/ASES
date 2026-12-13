"""Synthetic source-bound affine DSL benchmark; not general Gleam semantics."""
import hashlib,itertools,json,pathlib,random,re,statistics,subprocess,sys,time
OUT=pathlib.Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=True)
N=128
# Each program contains 128 isolated affine functions with distinct constants,
# and a forwarding entry per function. This grammar is deliberately tiny.
base="\n".join(f"fn worker{i}(x) = x + {i}\nfn entry{i}(x) = worker{i}(x)" for i in range(N))
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def parse(s):
    workers={};entries={}
    for line in s.splitlines():
        m=re.fullmatch(r"fn (worker\d+)\(x\) = x \+ (\d+)",line)
        if m:
            assert m[1] not in workers;workers[m[1]]=int(m[2]);continue
        m=re.fullmatch(r"fn (entry\d+)\(x\) = (worker\d+)\(x\)",line)
        assert m and m[1] not in entries,line
        entries[m[1]]=m[2]
    assert len(workers)==len(entries)==N and set(entries.values())<=workers.keys()
    return workers,entries
# Candidate generator is deterministic: proposed specializations fixed from initial snapshot.
w,e=parse(base)
candidates={k:w[v] for k,v in e.items()}
solver=subprocess.check_output(["z3","--version"],text=True).strip()
def frontier(k,w,e):
    # Bind exact resolved reference and arithmetic; no identity derived from topology alone.
    return sha(json.dumps({"entry":k,"target":e[k],"body_constant":w[e[k]],"candidate":candidates[k],"model":"integer-affine-v1","solver":solver},sort_keys=True))
def solve(ks,w,e):
    if not ks:return {},0
    script=["(set-logic QF_LIA)","(declare-const x Int)"]
    for k in ks:
        script.extend([f'(echo "{k}")',"(push)",f"(assert (not (= (+ x {w[e[k]]}) (+ x {candidates[k]}))))","(check-sat)","(pop)"])
    t=time.perf_counter_ns()
    p=subprocess.run(["z3","-in"],input="\n".join(script),text=True,capture_output=True,timeout=20)
    elapsed=(time.perf_counter_ns()-t)/1e6
    assert p.returncode==0,p.stderr
    lines=p.stdout.splitlines();assert len(lines)==2*len(ks)
    result=dict(zip(lines[::2],lines[1::2]))
    assert set(result)==set(ks) and set(result.values())<={"unsat","sat"}
    return result,elapsed
edits=[("base",base),
       ("repeat",base),
       ("body_change",base.replace("fn worker7(x) = x + 7\n","fn worker7(x) = x + 999\n")),
       ("retarget",base.replace("fn entry7(x) = worker7(x)","fn entry7(x) = worker8(x)")),
       ("two_changes",base.replace("fn worker17(x) = x + 17\n","fn worker17(x) = x + 1000\n").replace("fn worker19(x) = x + 19\n","fn worker19(x) = x + 1001\n")),
       ("restore",base)]
# Separate strategies; alternate ordering across repetitions. Caches per experiment.
rows=[]
for rep in range(5):
    cache={}
    for name,source in edits:
        order=["full","scoped"]
        random.Random(10+rep).shuffle(order)
        answers={}
        for strategy in order:
            t=time.perf_counter_ns()
            w,e=parse(source);keys={k:frontier(k,w,e) for k in sorted(e)}
            if strategy=="full":pending=list(keys)
            else:pending=[k for k,h in keys.items() if h not in cache]
            fresh,solver_ms=solve(pending,w,e)
            if strategy=="scoped":
                for k,result in fresh.items():cache[keys[k]]=result
                answer={k:cache[h] for k,h in keys.items()}
            else:answer=fresh
            total=(time.perf_counter_ns()-t)/1e6
            # Independent exact arithmetic oracle, not a graph-based approximation.
            expected={k:"unsat" if w[e[k]]==candidates[k] else "sat" for k in keys}
            assert answer==expected
            answers[strategy]=answer
            rows.append({"rep":rep,"snapshot":name,"strategy":strategy,"obligations":len(keys),"solved":len(pending),"reused":len(keys)-len(pending),"unsafe_candidates":sum(v=="sat" for v in answer.values()),"wall_ms":total,"solver_ms":solver_ms,"source_sha256":sha(source)})
        assert answers["full"]==answers["scoped"]
summary={}
for strategy in ("full","scoped"):
    r=[x for x in rows if x["strategy"]==strategy]
    summary[strategy]={"requests":len(r),"obligations":sum(x["obligations"] for x in r),"solved":sum(x["solved"] for x in r),"reused":sum(x["reused"] for x in r),"wall_ms":sum(x["wall_ms"] for x in r),"solver_ms":sum(x["solver_ms"] for x in r),"median_ms":statistics.median(x["wall_ms"] for x in r)}
report={"solver":solver,"summary":summary,"rows":rows,"limitations":["synthetic affine integer DSL, not a general program transformation","per-request parse and frontier computation included","in-memory cache, no persistent cache transfer or compiler overhead","independent exact arithmetic oracle validates solver classifications","no resource effects or termination changes in grammar"]}
(OUT/"verification-benchmark.json").write_text(json.dumps(report,indent=2))
(OUT/"source-fixtures.json").write_text(json.dumps(dict(edits),indent=2))
print(json.dumps(summary,indent=2))
