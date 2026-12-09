"""Replay preserved D/S TripN graph with portfolio objective, not historical timing."""
import gc
import json
import platform
from pathlib import Path
import time
import tracemalloc
from portfolio_oracle_v1 import validate
import portfolio_harness_v2 as original
from specialized import Prepared, solve as retained, original_trace
from delayed import Delayed, solve as stream
from verify_delayed import expected_selection

ROOT=Path(__file__).resolve().parents[5]
FIXTURES=ROOT/"docs/research/fixtures"
ARMS=("original","retained","stream")
def snapshot(cpu,ram,slots):
    source=json.loads((FIXTURES/"tripn-synthetic-s0.json").read_text())
    graph=json.loads((FIXTURES/"tripn-beds24-document-derived-v0.json").read_text())
    assert source["evidence_tier"]=="S" and source["historical_execution_claim"] is False
    assert graph["historical_execution_claim"] is False
    stages=source["stages"]
    assert len(stages)==18 and all(s["slots"]==1 for s in stages)
    assert {s["id"]:s["dependencies"] for s in stages}=={s["id"]:s["dependencies"] for s in graph["stages"]}
    horizon=sum(s["duration_ticks"] for s in stages)
    assert horizon==210
    tasks=[dict(id=s["id"],project="tripn",duration=s["duration_ticks"],
       cpu=s["cpu_millicores"],ram=s["ram_mib"],deadline=horizon,
       value=1,modes=["local"],deps=s["dependencies"]) for s in stages]
    return dict(horizon=horizon,accounts={},environments={"local":dict(cpu=cpu,ram=ram,slots=slots,account=None)},policy={"tripn":[]},tasks=tasks)
def independent(d,p):
    tasks={t["id"]:t for t in d["tasks"]};env=d["environments"]["local"]
    for k,v in p.items():
        t=tasks[k];assert v["env"]=="local"
        assert type(v["start"]) is int and 0<=v["start"]<=d["horizon"]-t["duration"]
        for dep in t["deps"]:assert dep in p and p[dep]["start"]+tasks[dep]["duration"]<=v["start"]
    for tick in range(d["horizon"]):
        active=[tasks[k] for k,v in p.items() if v["start"]<=tick<v["start"]+tasks[k]["duration"]]
        assert len(active)<=env["slots"]
        assert sum(t["cpu"] for t in active)<=env["cpu"]
        assert sum(t["ram"] for t in active)<=env["ram"]
    return max((v["start"]+tasks[k]["duration"] for k,v in p.items()),default=0)
def run(d,algorithm,width,arm):
    if arm=="original":
        p=original.greedy(d) if algorithm=="greedy" else original.beam(d,width)
        assert not validate(d,p)
    elif arm=="retained":p=retained(d,algorithm,width)
    else:p=stream(d,algorithm,width)
    return p
def work(name,d,algorithm,width):
    expected,stages,counts=original_trace(d,algorithm,width)
    assert expected==run(d,algorithm,width,"original")
    r=Prepared(d);p,trace=r.solve(algorithm,width,True,True)
    assert (p,trace)==(expected,stages)
    ords,n,_=expected_selection(d,algorithm,width,stages)
    q=Delayed(d);p,trace,actual=q.run(algorithm,width,"stream",True)
    assert (p,trace,actual)==(expected,stages,ords)
    assert q.count["state_copies"]==n and counts["attempted"]==q.count["attempted"]
    makespan=independent(d,expected)
    print("WORK",json.dumps(dict(name=name,algorithm=algorithm,width=width,stages=len(expected),makespan=makespan,plan=expected,counts={"original":dict(counts),"retained":dict(r.count),"stream":dict(q.count)})),flush=True)
    del stages,trace,r,q
    for i in range(7):
        for arm in ARMS[i%3:]+ARMS[:i%3]:
            gc.collect();a=time.perf_counter_ns();b=time.process_time_ns()
            p=run(d,algorithm,width,arm)
            cpu=(time.process_time_ns()-b)/1e6;wall=(time.perf_counter_ns()-a)/1e6
            assert p==expected and independent(d,p)==makespan
            print("TIME",json.dumps(dict(name=name,algorithm=algorithm,width=width,arm=arm,repeat=i,wall_ms=wall,cpu_ms=cpu)),flush=True)
    for arm in ARMS:
        gc.collect();tracemalloc.start()
        p=run(d,algorithm,width,arm)
        _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        assert p==expected
        print("MEM",json.dumps(dict(name=name,algorithm=algorithm,width=width,arm=arm,peak_bytes=peak)),flush=True)
if __name__=="__main__":
    print("PYTHON",platform.python_version(),platform.platform(),flush=True)
    for name,cpu,ram,slots in [("tripn-4g",2000,4096,2),("tripn-8g",4000,8192,4)]:
        d=snapshot(cpu,ram,slots)
        for algorithm,width in [("greedy",1),("beam",5)]:work(name,d,algorithm,width)
