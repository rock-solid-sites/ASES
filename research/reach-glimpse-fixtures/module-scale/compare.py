"""Compare generated named-call pairs with independently parsed BEAM AST.

Separate source vs lowered semantics; no indirect-site absence claim.
"""
import json,pathlib,sqlite3,sys,time,statistics,hashlib
out=pathlib.Path(sys.argv[1]); read=lambda n:json.loads((out/n).read_text())
status=read("cg-status.json")
assert status["index"]["state"]=="complete" and status["index"]["builtWithVersion"]=="1.6.7" and status["index"]["builtWithExtractionVersion"]==30
oracle=read("oracle.json");reach=read("reach.json")
def key(m,f,a):return f"{m.replace('@','/')}:{f}/{a}"
def ident(d):return key(d["module"],d["function"],d["arity"])
selected={key("gleam/option",f,a) for f,a in (("all",1),("all_loop",2),("values",1),("values_loop",2),("reverse_and_prepend",2),("map",2),("flatten",1),("then",2))}|{"probe:baseline/2","probe:fused/2"}
definitions={ident(r) for r in oracle}
assert selected<=definitions, selected-definitions
expected={(ident(r),ident(c)) for r in oracle if ident(r) in selected for c in r["calls"] if c["kind"]=="direct" and ident(c) in definitions}
dynamic={ident(r):sum(c["kind"]=="dynamic" for c in r["calls"]) for r in oracle if ident(r) in selected}
def canonical(s):
    return s.replace("::",":").replace("@","/")
with sqlite3.connect(f"file:{out/'generated.db'}?mode=ro",uri=True) as db:
    assert db.execute("pragma quick_check").fetchone()[0]=="ok"
    query="select s.qualified_name,t.qualified_name from edges e join nodes s on e.source=s.id join nodes t on e.target=t.id where e.kind='calls' and s.kind='function' and t.kind='function'"
    def cg():
        return {(canonical(s),canonical(t)) for s,t in db.execute(query) if canonical(s) in selected and canonical(t) in definitions}
    def rr():return {(ident(e["from"]),ident(e["to"])) for e in reach["edges"] if ident(e["from"]) in selected}
    def oracle_query():return {(ident(r),ident(c)) for r in oracle if ident(r) in selected for c in r["calls"] if c["kind"]=="direct" and ident(c) in definitions}
    def evaluate(fn):
        timings=[];ans=None
        for i in range(100):
            start=time.perf_counter_ns();v=fn();timings.append((time.perf_counter_ns()-start)/1e6)
            assert ans is None or ans==v;ans=v
        return {"pairs":sorted(ans),"missing":sorted(expected-ans),"extra":sorted(ans-expected),"agreement":len(expected&ans),"query_median_ms":statistics.median(timings)}
    reports={"compiler_generated_ast":evaluate(oracle_query),"codegraph_generated":evaluate(cg),"reach_native":evaluate(rr),"intersection":evaluate(lambda:cg()&rr()),"union":evaluate(lambda:cg()|rr())}
    assert reports["compiler_generated_ast"]["pairs"]==sorted(expected)
report={"selected":sorted(selected),"oracle_internal_pairs":sorted(expected),"dynamic_call_sites_in_generated_ast":dynamic,"providers":reports,"scope":"internal named call pairs in generated Erlang; Reach native differences may be lowering or analyzer coverage, not automatically errors","cold":{"compiler_emit":(out/"emit-metric.txt").read_text().strip(),"codegraph_index_ns":int((out/"cg-index-ns.txt").read_text()),"reach_build_us":reach["build_us"],"reach_process":(out/"reach-metric.txt").read_text().strip(),"oracle_process":(out/"oracle-metric.txt").read_text().strip()},"limitations":["query times on already materialized evidence; not full provider execution comparison","no runtime points-to or exhaustive independence","generated source paths and native source spans not conflated","no timing claim for upstream dependency installation"]}
(out/"comparison.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
