"""Summarize frozen source-claim revalidation receipts; no source or inference execution."""
import collections,json,pathlib,sys
P=pathlib.Path(sys.argv[1]);H=json.loads((P/"prepared.json").read_text());rows={r["id"]:r for r in H["rows"]};panel={r["id"]:r for r in H["panel"]}
def expected(k):return ("TRUE" if rows[k]["new"] else "FALSE") if k in rows else "UNKNOWN"
def add(a,keys):return {k:sum(x.get(k,0) or 0 for x in a) for k in keys}
def gen_score(rs):
    return {"n":len(rs),"correct":sum(r.get("label")==expected(r["id"]) for r in rs),"wrong":sum(r.get("label") in ("TRUE","FALSE") and r["label"]!=expected(r["id"]) for r in rs),"abstain":sum(r.get("label")=="UNKNOWN" for r in rs),"unusable":sum(r.get("label") not in ("TRUE","FALSE","UNKNOWN") for r in rs),"unknown_usage":sum(not isinstance(r.get("usage"),dict) or not isinstance(r["usage"].get("total_tokens"),int) for r in rs),**add([r.get("usage") or {} for r in rs],["prompt_tokens","completion_tokens","total_tokens","cost"]),"reasoning_reported":sum(((r.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens",0) or 0 for r in rs)}
a=collections.defaultdict(list)
for f in (P/"reviews").glob("*--*--*--*.json"):
    r=json.loads(f.read_text());a[(r["route"],r["id"],r["arm"])].append(r)
all_receipts=sum(a.values(),[])
final=[sorted(rs,key=lambda x:x["attempt"]!="first")[-1] for rs in a.values()]
assert len(final)==36
assert len(all_receipts)==36 # no retries in this completed run
general={m:{arm:gen_score([r for r in final if r["route"]==m and r["arm"]==arm]) for arm in ["direct","compact"]} for m in ["beam","nemotron"]}
general["all"]={arm:gen_score([r for r in final if r["arm"]==arm]) for arm in ["direct","compact"]}
for m in general:
    for arm in ["direct","compact"]:
        rs=[r for r in final if (m=="all" or r["route"]==m) and r["arm"]==arm and not rows[r["id"]]["gates"]["scoped"]]
        general[m][arm+"_changed_only"]=gen_score(rs)
        general[m][arm+"_with_guard"]={**gen_score(rs),"n_total":general[m][arm]["n"],"reused_correct":general[m][arm]["n"]-len(rs),"total_correct":gen_score(rs)["correct"]+general[m][arm]["n"]-len(rs)}
native=[]
for f in sorted(P.glob("clef-[0-9]*.json")):
    for r in json.loads(f.read_text()):
        a=r["result"];assert a["model"]=="clef";v=a["answers"]["selection"];label=v["choice"];p=v["probabilities"][label];c=a["answers"]["complete"]["noul"];u=a["usage"];assert u["output_tokens"]==0
        native.append({"id":r["id"],"arm":r["arm"],"label":label,"p":p,"complete":c,"correct":label==expected(r["id"]),"input":u["input_tokens"],"output":0,"prior_threshold_admits":label!="UNKNOWN" and p>=.8 and c>=.65})
assert len(native)==26
def native_score(rs):
    return {"n":len(rs),"correct":sum(r["correct"] for r in rs),"wrong":sum(not r["correct"] and r["label"]!="UNKNOWN" for r in rs),"abstain":sum(r["label"]=="UNKNOWN" for r in rs),"threshold_correct":sum(r["correct"] and r["prior_threshold_admits"] for r in rs),"threshold_wrong":sum(not r["correct"] and r["prior_threshold_admits"] for r in rs),"input_tokens":sum(r["input"] for r in rs),"output_tokens":0}
ns={arm:native_score([r for r in native if r["id"] in rows and r["arm"]==arm]) for arm in ["direct","compact"]}
ns["controls"]=native_score([r for r in native if r["id"] not in rows]);ns["all"]=native_score(native)
gates={g:{k:{"n":len(rs),"reuse":sum(r["gates"][g] for r in rs),"false_reuse":sum(r["gates"][g] and r["old"]!=r["new"] for r in rs),"revalidate":sum(not r["gates"][g] for r in rs)} for k,rs in [("all",list(rows.values())),("real",[r for r in rows.values() if r["kind"]=="real"]),("synthetic",[r for r in rows.values() if r["kind"]=="synthetic"])]} for g in next(iter(rows.values()))["gates"]}
out={"gates":gates,"general":general,"native":ns,"native_records":native,"general_records":[{k:r.get(k) for k in ("route","id","arm","label","usage","complete")} for r in final],"prompt_bytes":{arm:sum(len(r[arm].encode()) for r in panel.values()) for arm in ["direct","delta","compact"]},"notes":["Prior truth and manually scoped obligations are supplied by the frozen fixture; not independently established in this experiment. Review costs are actual for nine cases per route, not for all affected pairs.","Separate specialized input and general inference ledgers. No extrapolated future costs. Raw Clef predicate scores are not calibrated certainty."]}
(P/"results.json").write_text(json.dumps(out,indent=2))
print(json.dumps({k:v for k,v in out.items() if k not in ("native_records","general_records")},indent=2))
