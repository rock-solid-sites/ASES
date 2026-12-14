"""Independent exhaustive mailbox-order oracle and actual receipt validation.

Owner order is evidence, not assumed order. Compare labelled terminal outcomes
and final resource/budget state; include retry responses. No time/trace equivalence.
"""
import itertools,json,pathlib,sys,hashlib
out=pathlib.Path(sys.argv[1])
def replay(rel,capacity,order):
    vals=[0,0];remaining=capacity;ledger={"l":"prepared","r":"prepared"};events=[]
    for i,label in enumerate(order,1):
        token=label[0];op=label[1];status=ledger[token]
        if op in ("c","r") and status=="prepared":
            if remaining:
                remaining-=1;vals[0 if token=="l" or rel=="same" else 1]+=1
                status="committed"
            else:status="denied"
            ledger[token]=status
        elif op=="x" and status=="prepared":status="cancelled";ledger[token]=status
        reply="too_late" if op=="x" and status=="committed" else status
        events.append((i,label,reply,remaining,*vals))
    return events,(remaining,*vals,ledger["l"],ledger["r"],ledger["l"],ledger["r"])
cases=[];cur=None
for line in (out/"runtime.log").read_text().splitlines():
    if not line:continue
    p=line.split()
    if p[0]=="CASE":
        assert cur is None
        cur={"rep":int(p[1]),"relation":p[2],"capacity":int(p[3]),"kind":p[4],"events":[]}
    elif p[0]=="EV":
        assert cur is not None
        cur["events"].append((int(p[1]),p[2],p[3],*map(int,p[4:])))
    elif p[0]=="END":
        cur["end"]=(*map(int,p[1:4]),*p[4:]);cases.append(cur);cur=None
    else:raise AssertionError(line)
assert cur is None and len(cases)==128
assert len({(x["rep"],x["relation"],x["capacity"],x["kind"]) for x in cases})==128
summary={};checked=0
for rel,cap,kind in itertools.product(("same","distinct"),(1,2),("commit_only","race")):
    labels=("lc","rc") if kind=="commit_only" else ("lc","lx","rc","rx")
    orders=list(itertools.permutations(labels))
    possible={}
    for order in orders:
        es,end=replay(rel,cap,(*order,"lr","rr"))
        # request-labelled outcomes: exclude owner sequence and intermediate
        # counter/budget snapshots from the equivalence observation.
        obs=(tuple(sorted((e[1],e[2]) for e in es)),end)
        possible[order]=(es,end,obs);checked+=1
    observed=set()
    for c in cases:
        if (c["relation"],c["capacity"],c["kind"])!=(rel,cap,kind):continue
        order=tuple(e[1] for e in c["events"][:-2])
        assert order in possible
        es,end,_=possible[order]
        assert c["events"]==es and c["end"]==end,(c,es,end)
        observed.add(order)
    # Equivalence across all legal schedules, not merely observed schedules.
    outcomes={v[2] for v in possible.values()}
    summary[f"{rel}/{cap}/{kind}"]={"legal_orders":len(orders),"observed_orders":len(observed),"distinct_labelled_outcomes":len(outcomes),"schedule_independent":len(outcomes)==1}
assert summary["distinct/2/commit_only"]["schedule_independent"]
assert summary["same/2/commit_only"]["schedule_independent"]
assert not summary["distinct/1/commit_only"]["schedule_independent"]
assert all(not v["schedule_independent"] for k,v in summary.items() if k.endswith("/race"))
report={"actual_concurrent_trials":len(cases),"exhaustive_order_checks":checked,"summary":summary,"scope":"actual concurrent BEAM clients, one live serialized owner, preprepared tokens, shared finite capacity, labelled responses and final state; all legal mailbox permutations modeled, only observed subset executed, no distributed durability/liveness or arbitrary concurrency proof","source_sha256":hashlib.sha256((out/"concurrent_probe.erl").read_bytes()).hexdigest()}
(out/"report.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
