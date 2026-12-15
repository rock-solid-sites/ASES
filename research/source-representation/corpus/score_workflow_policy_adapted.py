"""Score actual matched source-review receipts and replay guarded policy lifetime.
All source/model data is read-only. No target execution or new inference.
"""
import ast,collections,hashlib,itertools,json,pathlib,sys
P=pathlib.Path(sys.argv[1]);H=json.loads((P/"prepared.json").read_text());L=json.loads((P/"lifetime-spec.json").read_text());tasks={t["id"]:t for t in H["tasks"]}
def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"))
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def eq(a,b):return type(a)is type(b) and a==b
def syntax_eq(a,b):
    if not isinstance(a,str) or not isinstance(b,str):return False
    try:return ast.dump(ast.parse(a,mode="eval"),include_attributes=False)==ast.dump(ast.parse(b,mode="eval"),include_attributes=False)
    except (ValueError,SyntaxError):return False
def field_eq(a,b,kind):
    if eq(a,b):return True
    if kind=="defaults" and type(a)is type(b)is dict and set(a)==set(b):return all(syntax_eq(a[k],b[k]) for k in b)
    return False
def grade(a,t,arm):
    expected={} if arm=="residual" else {k:(v,kind) for k,method,kind,v in t["exact"]}
    if t.get("residual"):expected["assessment"]=(t["residual"]["gold"],"assessment")
    raw=a if type(a)is dict else {}
    strict_fields=sum(eq(raw.get(k),v) and k in raw for k,(v,kind) in expected.items())
    equiv_fields=sum(field_eq(raw.get(k),v,kind) and k in raw for k,(v,kind) in expected.items())
    fmt=type(a)is dict and set(a)==set(expected)
    return {"strict_fields":strict_fields,"equiv_fields":equiv_fields,"fields":len(expected),"format":fmt,"strict":fmt and strict_fields==len(expected),"equiv":fmt and equiv_fields==len(expected),"assessment_correct":raw.get("assessment")==t["residual"]["gold"] if t.get("residual") else None}
trials=collections.defaultdict(list)
for f in (P/"trials").glob("*--*--*--*.json"):
    a=json.loads(f.read_text());trials[a["route"],a["task"],a["arm"]].append(a)
for a in trials.values():a.sort(key=lambda r:r["attempt"]!="first")
routes=sorted({k[0] for k in trials});assert len(routes)==2
def costs(a):
    u=[r["usage"] for r in a if isinstance(r.get("usage"),dict) and isinstance(r["usage"].get("total_tokens"),int)]
    return {"calls":len(a),"complete":sum(bool(r["complete"]) for r in a),"unknown_usage":len(a)-len(u),"input":sum(x.get("prompt_tokens",0) for x in u),"output":sum(x.get("completion_tokens",0) for x in u),"tokens":sum(x["total_tokens"] for x in u),"reasoning_reported":sum((x.get("completion_tokens_details") or {}).get("reasoning_tokens",0) or 0 for x in u),"reported_cost":sum(float(x.get("cost",0) or 0) for x in u)}
graded=[]
for name in routes:
    for t in tasks.values():
        for arm in ["direct"]+(["residual"] if t.get("residual") else []):
            a=trials[name,t["id"],arm];assert a,(name,t["id"],arm)
            last=a[-1];parsed=last.get("parsed") if last["complete"] else None;adapted=False
            if arm=="residual" and last["complete"] and parsed is None and isinstance(last.get("answer"),str) and last["answer"].strip() in t["residual"]["options"]:
                parsed={"assessment":last["answer"].strip()};adapted=True
            g=grade(parsed,t,arm)
            graded.append({"route":name,"task":t["id"],"arm":arm,"grade":g,"usage":costs(a),"answer":parsed,"complete":last["complete"],"format_adapter_applied":adapted})
def addcost(rs):return {k:sum(r["usage"][k] for r in rs) for k in rs[0]["usage"]} if rs else {}
def summary(name):
    rs=[r for r in graded if name=="all" or r["route"]==name];d=[r for r in rs if r["arm"]=="direct"];a=[r for r in rs if r["arm"]=="residual"]
    exact=sum(len(tasks[r["task"]]["exact"]) for r in d)
    return {"direct":{"usage":addcost(d),"strict":sum(r["grade"]["strict"] for r in d),"equiv":sum(r["grade"]["equiv"] for r in d),"tasks":len(d),"strict_fields":sum(r["grade"]["strict_fields"] for r in d),"equiv_fields":sum(r["grade"]["equiv_fields"] for r in d),"fields":sum(r["grade"]["fields"] for r in d),"behavior_correct":sum(r["grade"]["assessment_correct"] is True for r in d)},"hybrid":{"usage":addcost(a),"strict":len(d)-len(a)+sum(r["grade"]["strict"] for r in a),"tasks":len(d),"strict_fields":exact+sum(r["grade"]["strict_fields"] for r in a),"fields":exact+len(a),"behavior_correct":sum(r["grade"]["assessment_correct"] is True for r in a),"mechanical_bypasses":len(d)-len(a)}}
answer_results={k:summary(k) for k in routes+["all"]}
policy=[]
cases={r["id"]:r for r in H["spec"]["policy_cases"]+L["additional_policy_cases"]}
for file in ("policy-decisions.json","investment-decisions.json"):
    for r in json.loads((P/file).read_text()):
        x=r["result"];assert x["model"]==r["model"] and x["usage"]["output_tokens"]==0
        s=x["answers"]["selection"];v=s["choice"];p=s["probabilities"][v];c=x["answers"]["complete"]["noul"];correct=v in cases[r["id"]]["expected"]
        policy.append({"group":file,"id":r["id"],"model":r["model"],"choice":v,"p":p,"complete":c,"correct":correct,"threshold_approval":v!="abstain" and p>=.8 and c>=.65,"input":x["usage"]["input_tokens"]})
policy_results={}
for g in ("policy-decisions.json","investment-decisions.json","all"):
    for m in ("clef","clef-flash"):
        a=[r for r in policy if r["model"]==m and (g=="all" or r["group"]==g)]
        policy_results[g+"/"+m]={"n":len(a),"correct":sum(r["correct"] for r in a),"wrong":sum(not r["correct"] for r in a),"threshold_correct":sum(r["correct"] and r["threshold_approval"] for r in a),"threshold_wrong":sum(not r["correct"] and r["threshold_approval"] for r in a),"input":sum(r["input"] for r in a),"output":0}
# This posthoc structured-contract comparator is intentionally given facts
# supplied by a caller/owner, not inferred from natural language.
def typed(c):
    if c["mode"]=="runtime":return "defer"
    if c["shared"]:return "joint"
    if not c["retention"]:return "direct"
    return "ledger" if c["mode"]=="structural" else "hybrid"
typed_results=[{"id":k,"choice":typed(v),"correct":typed(v) in cases[k]["expected"]} for k,v in L["typed_contracts"].items()]
# Retention record scope: full immutable module snapshot + complete task
# contract, not a claim about external dependencies or runtime behavior.
# Reserve capacity for at most all defined source-bound assessment records,
# using actual serialized lengths. No future demand is used for online choices.
bygrade={(r["route"],r["task"],r["arm"]):r for r in graded}
packages={}
for h,m in H["modules"].items():
    records={}
    for t in tasks.values():
        if t["h"]==h and t.get("residual"):
            rec={"task":t["id"],"source":m["source"]["sha256"],"contract":sha(canon({"question":t["question"],"symbols":t["symbols"],"exact":[x[:3] for x in t["exact"]],"options":t["residual"]["options"]})),"assessment":t["residual"]["gold"],"approval":"frozen-reference-exact-option","scope":"pinned-static-source"}
            records[t["id"]]=len(canon(rec).encode())
    packages[h]={"ledger_bytes":m["ledger_bytes"],"record_bytes":records,"package_bytes":m["ledger_bytes"]+sum(records.values())}
def generate(s):
    out=[]
    for i in range(s["cycles"]):
        ts=list(tasks.values())
        if s["pattern"]=="structural-plus-first-mixed" and i>0:ts=[t for t in ts if not t.get("residual")]
        if s["pattern"]=="signer-biased":
            if i==0:ts=sorted(ts,key=lambda t:t["h"]!="url")
            elif i%6!=0:ts=[t for t in ts if t["h"]=="signer"]
        for t in ts:
            out.append({"cycle":i,"task":t["id"],"h":t["h"],"residual":bool(t.get("residual")),"mutation":s["mutation"]=="every-fifth-cycle" and i%5==4,"runtime":s["runtime_after"] is not None and i>=s["runtime_after"]})
    return out
def simulate(name,s,policy,allowed=None):
    es=generate(s);modes=collections.Counter();seen=collections.Counter();reserved={};records=set();pending=set();tok=0;unknown_cost=0;peak=0;reviewed=0
    cap=sum(x["package_bytes"] for x in packages.values()) if s["cap"]=="both" else max(x["package_bytes"] for x in packages.values())
    for e in es:
        if e["runtime"]:modes["deferred_runtime"]+=1;continue
        t=tasks[e["task"]];h=e["h"];key=t["id"];seen[key]+=1;mut=e["mutation"]
        # Both runtime and changed evidence are checked before reuse.
        if policy=="direct":
            modes["general_calls"]+=1
            if mut:unknown_cost+=1
            else:tok+=bygrade[name,key,"direct"]["usage"]["tokens"]
            continue
        eligible_for_retention=policy in ("ledger","qualified","adaptive","hindsight") and not mut and (allowed is None or h in allowed) and (policy!="adaptive" or seen[key]>=2)
        size=packages[h]["ledger_bytes"] if policy=="ledger" else packages[h]["package_bytes"]
        if h not in reserved and eligible_for_retention:
            if sum(reserved.values())+size<=cap:reserved[h]=size;modes["module_admissions"]+=1;peak=max(peak,sum(reserved.values()))
            else:modes["capacity_denials"]+=1
        # Original ledger available after first build; no stale source use.
        if h in reserved and not mut:
            if h in pending:modes["ledger_hits"]+=1
            else:pending.add(h);modes["index_builds"]+=1
        else:modes["index_builds"]+=1
        if not e["residual"]:modes["closed_structural"]+=1;continue
        if mut:
            modes["general_calls"]+=1;unknown_cost+=1;modes["changed_residual_requires_fresh"]+=1;continue
        if key in records:
            modes["verified_assessment_reuses"]+=1;continue
        modes["general_calls"]+=1
        rec=bygrade[name,key,"residual"];tok+=rec["usage"]["tokens"]
        if policy in ("qualified","adaptive","hindsight") and h in reserved and rec["grade"]["strict"] and (policy!="adaptive" or seen[key]>=2):
            # Frozen exact assessment reference is independent of model result.
            # Qualification effort beyond this test is unmeasured.
            records.add(key);reviewed+=1
    assert peak<=cap
    return {"events":len(es),"counts":dict(modes),"original_receipt_token_replay":tok,"changed_source_calls_without_cost_receipt":unknown_cost,"peak_reserved_bytes":peak,"capacity_bytes":cap,"retained_modules":list(reserved),"approved_assessment_records":len(records),"independent_approval_events":reviewed}
replays={}
for name in routes:
    replays[name]={}
    for s in L["scenarios"]:
        x={p:simulate(name,s,p) for p in ("direct","ondemand","ledger","qualified","adaptive")}
        cap=x["qualified"]["capacity_bytes"]
        # Offline upper-bound retention module selection; uses future demand.
        choices=[set(y) for i in range(len(packages)+1) for y in itertools.combinations(packages,i) if sum(packages[h]["package_bytes"] for h in y)<=cap]
        xs=[simulate(name,s,"hindsight",a) for a in choices]
        x["hindsight"]=min(xs,key=lambda r:(r["counts"].get("general_calls",0),r["original_receipt_token_replay"],r["peak_reserved_bytes"]))
        x["independent_both_retention_over_cap"]=sum(v["package_bytes"] for v in packages.values())>cap
        replays[name][s["id"]]=x
out={"answer_results":answer_results,"graded":graded,"policy_results":policy_results,"policy_records":policy,"typed_contract_comparator":typed_results,"retention_packages":packages,"replays":replays,"limitations":["Actual metering only on original eight source tasks; replay repeats measured receipt costs as fixed anchors, not new model execution.","Only exact assessed option validated by independent frozen reference; not open-ended semantic verification or production authorization.","On-demand structural extraction has same general-inference requirements as retaining syntax ledger; local index-build counters are not CPU measurements.","New source and runtime obligations not solved in replay; changed-source calls counted without invented usage; runtime deferred.","Capacity is a synthetic shared budget using measured serialized record sizes, reservations include known finite records; no external source storage, allocator metadata, or maintenance costs.","Full module identity for semantic assessment conservative; no reuse across changed source even if selected facts unchanged. Revert can reuse exact earlier snapshot.","Hindsight sees future demand; not a deployable predictor. No specialized tokens added to general-model tokens."]}
(P/"results-adapted.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({"actual":answer_results,"policy":policy_results,"packages":packages,"replay":{k:{s:{p:{"calls":v["counts"].get("general_calls",0),"index_builds":v["counts"].get("index_builds",0),"reuse":v["counts"].get("verified_assessment_reuses",0),"reviewed":v["independent_approval_events"],"replayed_tokens":v["original_receipt_token_replay"],"unknown_cost":v["changed_source_calls_without_cost_receipt"],"deferred":v["counts"].get("deferred_runtime",0),"modules":v["retained_modules"]} for p,v in a.items() if isinstance(v,dict)} for s,a in u.items()} for k,u in replays.items()}},indent=2))
