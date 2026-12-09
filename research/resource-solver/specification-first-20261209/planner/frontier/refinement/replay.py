import json,sys,time,copy
from pathlib import Path
# The previous verify module is the frozen corpus, not a new generator.
from verify import labelled,generated,snapshot,task,req,cloud,pos
from frontier import exact,records,dominates,independent_errors
from delayed import Descriptor
from refined import Refined,solve,witness

def check(m=None):
    r=dict(labelled())["narrow-trap"]
    q=Refined(r,True,False,m)
    s=q.empty()
    c=q.lookup["a","local",0]
    assert not q.anticipates(s,c),("BEHAVIOR",m,"future slot")
    assert q.anticipates(s,q.lookup["a","local",2])
    # Same frozen slot is not counted a second time when processing the fixed task.
    s=q.extend(s,q.lookup["a","local",2])
    assert q.anticipates(s,q.lookup["z","local",0]),("BEHAVIOR",m,"double counted fixed")

    d=snapshot(6);cloud(d,"a","cloud-a",credits=2,reserve=1,period=3)
    d["environments"]["cloud-a2"]=dict(cpu=2,ram=4,slots=1,account="a")
    d["tasks"]=[task("a",1,6,modes=("cloud-a2",)),task("z",1,6,modes=("cloud-a",))]
    r=req(d,["a"],{"z":pos("cloud-a",1)})
    q=Refined(r,True,False,m)
    assert not q.anticipates(q.empty(),q.lookup["a","cloud-a2",0]),("BEHAVIOR",m,"future shared credit")
    assert q.anticipates(q.empty(),q.lookup["a","cloud-a2",3])

    d=snapshot(6);d["environments"]["other"]=d["environments"]["local"].copy()
    d["tasks"]=[task("a",2,6,modes=("other",)),task("z",1,6,deps=("a",))]
    r=req(d,["z"],{"z":pos("local",2)})
    q=Refined(r,True,False,m)
    assert not q.anticipates(q.empty(),q.lookup["a","other",1]),("BEHAVIOR",m,"future predecessor")
    assert q.anticipates(q.empty(),q.lookup["a","other",0])

    d=snapshot(4);d["tasks"]=[task("a",1,4)]
    q=Refined(req(d,["a"]),False,True,m)
    s=q.empty()
    # Two equal vectors via different plans, then one different vector.
    # Actual first two placements must be equal vector: make two environments.
    d["environments"]["other"]=d["environments"]["local"].copy()
    d["tasks"][0]["modes"]=["local","other"]
    q=Refined(req(d,["a"]),False,True,m)
    ds=list(q.enumerate_descriptors([q.empty()],"a",2))
    out=q.select(iter(ds),2,"stream")
    assert len({q.vector(x.parent,x.choice) for x in out})==2,("BEHAVIOR",m,"diverse vectors")
    out=q.select(iter(ds),len(ds),"stream")
    assert len(out)==len(ds)
    print("TARGETED PASS",flush=True)

def clock(fn,*args):
    a=time.perf_counter_ns();b=time.process_time_ns()
    result=fn(*args)
    return result,(time.perf_counter_ns()-a)/1e6,(time.process_time_ns()-b)/1e6

def replay(name,r,heldout=False):
    before=copy.deepcopy(r)
    (ref,total,feasible,unique),wall,cpu=clock(exact,r)
    for p in ref.values():witness(r,p)
    print("REF",json.dumps(dict(name=name,heldout=heldout,enumerated=total,feasible=feasible,
         frontier=records(ref),wall_ms=wall,cpu_ms=cpu)),flush=True)
    for width in (1,5,20,100):
        for arm,a,d in [("baseline",False,False),("anticipate",True,False),("diverse",False,True),("combined",True,True)]:
            (f,counts,found),wall,cpu=clock(solve,r,width,a,d)
            recovered=len(set(ref)&set(f))
            dominated=sum(any(dominates(v,u) for v in ref) for u in f)
            assert recovered+dominated==len(f)
            assert all(not independent_errors(r,p) for p in f.values())
            assert counts.get("max_retained",0)<=width
            if name=="narrow-trap" and a:assert f and recovered==len(ref)
            assert ref or not f
            print("RUN",json.dumps(dict(name=name,heldout=heldout,width=width,arm=arm,
                  exact_vectors=len(ref),recovered=recovered,dominated=dominated,missed=len(ref)-recovered,
                  found_plans=found,frontier=records(f),counts=counts,wall_ms=wall,cpu_ms=cpu)),flush=True)
    assert r==before

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--mutant":check(sys.argv[2])
    else:
        check()
        for name,r in labelled():replay(name,r)
        for count,seeds in [(3,range(21,25)),(4,range(31,35)),(3,range(41,43)),(4,range(43,45))]:
            for seed in seeds:replay(f"seed-{count}-{seed}",generated(seed,count),seed>=41)
