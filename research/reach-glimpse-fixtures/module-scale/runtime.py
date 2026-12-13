"""Measure full clean checks/runtime against exact whole-task reuse, same observations."""
import pathlib,json,sys,subprocess,time,hashlib,shutil,statistics
root,out=map(pathlib.Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
def fingerprint(d):
    data={str(p.relative_to(d)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.rglob("*")) if p.is_file() and "build" not in p.relative_to(d).parts}
    env={"compiler":hashlib.sha256(pathlib.Path(shutil.which("gleam")).read_bytes()).hexdigest(),"node":subprocess.check_output(["node","--version"],text=True).strip(),"otp":subprocess.check_output(["erl","-noshell","-eval",'io:format("~s",[erlang:system_info(otp_release)]),halt().'],text=True).strip()}
    return hashlib.sha256(json.dumps({"sources":data,"env":env,"task":"all-upstream-option-tests+effect-probe-both-targets"},sort_keys=True).encode()).hexdigest()
def execute(d):
    rows=[]
    for target in ("erlang","javascript"):
        shutil.rmtree(d/"build",ignore_errors=True)
        t=time.perf_counter_ns(); p=subprocess.run(["/usr/bin/time","-f","METRIC %e %M","gleam","run","--target",target,"-m","verify"],cwd=d,text=True,capture_output=True,timeout=60);ms=(time.perf_counter_ns()-t)/1e6
        metric=next(x for x in p.stderr.splitlines() if x.startswith("METRIC "))
        rows.append({"target":target,"exit":p.returncode,"ms":ms,"peak_rss_kib":int(metric.split()[2]),"stdout":p.stdout,"stderr":p.stderr})
    return rows
# Baseline/changed/negative then repeat; same source identities and observed outcome.
keys={n:fingerprint(root/n) for n in ("baseline","fused","wrong")};assert len(set(keys.values()))==3
cache={};rows=[]
for rep in range(2):
    for name in keys:
        for strategy in (("full","reuse") if rep==0 else ("reuse","full")):
            t=time.perf_counter_ns();key=keys[name];hit=strategy=="reuse" and key in cache
            if hit:results=cache[key]
            else:
                results=execute(root/name)
                if strategy=="reuse":cache[key]=results
            exits=[r["exit"] for r in results]
            assert all(x==0 for x in exits) if name!="wrong" else all(x!=0 for x in exits),(name,results)
            if name=="wrong":assert all("Pattern match failed" in r["stderr"]+r["stdout"] for r in results),results
            rows.append({"rep":rep,"variant":name,"strategy":strategy,"hit":hit,"wall_ms":(time.perf_counter_ns()-t)/1e6,"exits":exits,"commands":[] if hit else results})
    (out/"runtime-rows.json").write_text(json.dumps(rows,indent=2))
summary={}
for s in ("full","reuse"):
    r=[x for x in rows if x["strategy"]==s]
    summary[s]={"requests":len(r),"executed":sum(not x["hit"] for x in r),"wall_ms":sum(x["wall_ms"] for x in r),"peak_child_rss_kib":max(z["peak_rss_kib"] for x in r for z in x["commands"])}
(out/"runtime-summary.json").write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
