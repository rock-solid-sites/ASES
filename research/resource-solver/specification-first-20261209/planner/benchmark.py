"""End-to-end timing, independent final validation, and separate allocation run."""
import copy
import gc
import json
import platform
import time
import tracemalloc
from test_portfolio_v2 import sample
from portfolio_harness_v0 import fixture
from portfolio_scenarios_v2 import scenario
from portfolio_oracle_v1 import validate
import portfolio_harness_v2 as original
from specialized import solve, Prepared, original_trace

ARMS=("baseline","rebuild","retained")
def run(d,algorithm,width,arm):
    if arm=="baseline":
        p=original.greedy(d) if algorithm=="greedy" else original.beam(d,width)
        assert not validate(d,p)
        return p
    return solve(d,algorithm,width,retain=arm=="retained")

def work(name,d,algorithm,width):
    expected,stages,oc=original_trace(d,algorithm,width)
    counts={"baseline":dict(oc)}
    for arm in ARMS[1:]:
        q=Prepared(d)
        p,trace=q.solve(algorithm,width,arm=="retained",True)
        assert p==expected and trace==stages
        counts[arm]=dict(q.count)
    print("WORK",json.dumps(dict(name=name,algorithm=algorithm,width=width,counts=counts,
          metric=original.metric(d,expected),plan=expected),sort_keys=True),flush=True)
    for rep in range(7):
        order=ARMS[rep%3:]+ARMS[:rep%3]
        for arm in order:
            gc.collect()
            a=time.perf_counter_ns();b=time.process_time_ns()
            p=run(d,algorithm,width,arm)
            cpu=(time.process_time_ns()-b)/1e6;wall=(time.perf_counter_ns()-a)/1e6
            assert p==expected
            print("TIME",json.dumps(dict(name=name,algorithm=algorithm,width=width,arm=arm,repeat=rep,wall_ms=wall,cpu_ms=cpu)),flush=True)
    for arm in ARMS:
        gc.collect();tracemalloc.start()
        p=run(d,algorithm,width,arm)
        _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        assert p==expected
        print("MEM",json.dumps(dict(name=name,algorithm=algorithm,width=width,arm=arm,peak_bytes=peak)),flush=True)
    # Precompute only (includes immutable copy, static validation, mode enumeration).
    for rep in range(7):
        a=time.perf_counter_ns();q=Prepared(d);ms=(time.perf_counter_ns()-a)/1e6
        print("PREP",json.dumps(dict(name=name,algorithm=algorithm,width=width,repeat=rep,wall_ms=ms)),flush=True)

def main():
    print("PYTHON",platform.python_version(),platform.platform(),flush=True)
    work("sample",sample(),"beam",5)
    work("project-fixture",fixture(),"beam",30)
    for count in (8,12):
        for seed in (2,7):
            d=scenario(seed,count)
            for width in (5,30):work(f"scenario-{count}-{seed}",d,"beam",width)
    work("sample",sample(),"greedy",1)
    work("scenario-8-2",scenario(2,8),"greedy",1)

if __name__=="__main__":
    main()
