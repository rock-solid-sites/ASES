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
from specialized import solve as specialized_solve, Prepared, original_trace
from delayed import solve, Delayed
from verify_delayed import expected_selection
ARMS=("baseline","retained","sort","stream")
def run(d,algorithm,width,arm):
    if arm=="baseline":
        p=original.greedy(d) if algorithm=="greedy" else original.beam(d,width)
        assert not validate(d,p)
        return p
    if arm=="retained":return specialized_solve(d,algorithm,width)
    return solve(d,algorithm,width,arm)

def work(name,d,algorithm,width):
    expected,stages,oc=original_trace(d,algorithm,width)
    ords,n,skips=expected_selection(d,algorithm,width,stages)
    counts={"baseline":dict(oc)}
    q=Prepared(d);p,trace=q.solve(algorithm,width,True,True)
    assert (p,trace)==(expected,stages)
    counts["retained"]=dict(q.count)
    for arm in ("sort","stream"):
        q=Delayed(d);p,trace,actual=q.run(algorithm,width,arm,True)
        assert (p,trace,actual)==(expected,stages,ords)
        assert q.count["state_copies"]==n
        counts[arm]=dict(q.count)
    print("WORK",json.dumps(dict(name=name,algorithm=algorithm,width=width,counts=counts,metric=original.metric(d,expected),plan=expected),sort_keys=True),flush=True)
    for rep in range(7):
        for arm in ARMS[rep%4:]+ARMS[:rep%4]:
            gc.collect();a=time.perf_counter_ns();b=time.process_time_ns()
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
def main():
    print("PYTHON",platform.python_version(),platform.platform(),flush=True)
    work("sample",sample(),"beam",5)
    work("project-fixture",fixture(),"beam",30)
    for count in (8,12):
        for seed in (2,7):
            for width in (5,30):work(f"scenario-{count}-{seed}",scenario(seed,count),"beam",width)
    work("sample",sample(),"greedy",1)
    work("scenario-8-2",scenario(2,8),"greedy",1)
if __name__=="__main__":main()
