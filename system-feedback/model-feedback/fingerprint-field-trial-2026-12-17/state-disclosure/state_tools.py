import json,pathlib,subprocess,hashlib
P=pathlib.Path
def enc(x):return json.dumps(x,ensure_ascii=False,separators=(",",":")).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def load(p):return json.loads(P(p).read_bytes())
def console(args,o=None):
 p=subprocess.run(["falsework-console","source",*args],input=enc(o) if o is not None else None,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 return json.loads(p.stdout)
DATA={}
for n in ("02","03"):
 receipt=load("artifact-receipt"+n+".json")
 # FP02 prior complete artifact receipt includes logs; only retained required files copied.
 for f in ("report.json","manifest.json","input.json","go.json","python.json")+(("cases.json",) if n=="03" else ()):
  assert sha((P("results"+n)/f).read_bytes())==receipt["files"][f]
 DATA[n]={"receipt":receipt,"report":load("results"+n+"/report.json"),"manifest":load("results"+n+"/manifest.json")}
DATA["03"]["cases"]=load("results03/cases.json")
H="7166384f07f99fd10e14bd2426ee7784"
def schema(name,desc,props=None,required=None):
 return {"type":"function","function":{"name":name,"description":desc,"parameters":{"type":"object","properties":props or {},"required":required or [],"additionalProperties":False}}}
metadata=console(["discover","--operation","collect","--operation","resolve_citations"])
assert metadata["status"]=="discovered"
TOOLS={x["function"]["name"]:x for x in [
 schema("inspect_donor_results","Read verified FP-COMP-03B donor-derived projected header comparison and eligible selection counts."),
 schema("inspect_control_results","Read verified FP-COMP-02 native scalar and version control mismatch counts."),
 schema("verify_provenance","Read retained experiment receipts, protocol hashes, donor shard coverage and native merge source identity."),
 schema("collect_merge_source","Read exact pinned recursive merge implementation via existing Console collect. "+metadata["operations"]["collect"]["summary"]),
 schema("validate_merge_citation","Resolve citation to delivered merge span, not entailment. "+metadata["operations"]["resolve_citations"]["summary"],{"ref":{"type":"string","pattern":"^[0-9a-f]{24}$"}},["ref"]),
 schema("inspect_counterexample","Read exact observed FP02 scalar discrepancy in both merge directions or version discrepancy, for both engines.",{"case":{"type":"string","enum":["scalar","version"]}},["case"]),
 schema("discover_relevant","Discover available read-only research capabilities; broaden on demand, no authority grant.",{"include":{"type":"string","enum":["all","discrepancy"]}},["include"])
]}
INITIAL=[n for n in TOOLS if n!="inspect_counterexample"]
def merge_source():
 z=console(["invoke"],{"version":1,"operation":"collect","evidence_id":H,"view":"contiguous"})
 assert z["status"]=="succeeded" and z["verified"] and z["evidence_id"]==H
 for d in DATA.values():
  m=[x for x in d["manifest"] if x["repo"]==z["repository"] and x["path"]==z["result"]["path"]]
  assert len(m)==1 and m[0]["sha256"]==z["result"]["file_sha256"] and m[0]["revision"]==z["revision"]
 return z
def blocked(reason):return {"status":"blocked","reason":reason}
class Session:
 def __init__(self,condition):
  self.active=list(TOOLS) if condition=="static" else list(INITIAL);self.done=set();self.witnesses=set();self.events=[];self.source=None
 def reveal(self,reason):
  if "inspect_counterexample" not in self.active:
   self.active.append("inspect_counterexample");self.events.append({"reason":reason,"added":"inspect_counterexample"})
 def observe(self,event):
  # Internal event derived from actual verified data, not a model argument.
  if event.get("verified_artifact") is not True:return
  if event.get("run_id")!=DATA["02"]["receipt"]["run_id"]:return
  if event.get("report_sha256")!=DATA["02"]["receipt"]["files"]["report.json"]:return
  if event.get("positive_cases"):self.reveal("verified retained control discrepancy")
 def invoke(self,name,args):
  if not isinstance(args,dict):return blocked("Use a JSON object.")
  if name not in TOOLS or set(args)!=set(TOOLS[name]["function"]["parameters"]["required"]):return blocked("Invalid scoped tool arguments; inspect exact schema.")
  if name=="discover_relevant":
   if args["include"] not in ("all","discrepancy"):return blocked("Use all or discrepancy.")
   self.reveal("explicit discovery request")
   return {"status":"discovered","operations":[TOOLS[n] for n in self.active]}
  if name=="inspect_donor_results":
   d=DATA["03"];c=d["cases"];r=d["report"]
   z={"status":"succeeded","verified_artifact":True,"run_id":d["receipt"]["run_id"],"report_sha256":d["receipt"]["files"]["report.json"],"shared_names":c["shared_names"],"eligible_names":c["eligible_names"],"selected_names":[x["name"] for x in c["selected"]],"observations":r["observations"],"datasets":r["datasets"],"comparison_counts":{lang:{m:sum(x["comparisons"][m]["presence_mismatches"] for x in r["results"][lang].values() if m in x["comparisons"]) for m in ("AB","BA","union")} for lang in ("go","python")},"scope":r["limits"],"note":"Pair-specific synthetic header projections; zero eligible same-key conflicts is a selection result, not proof of equivalence."}
   self.done.add("donor");self.observe(z);return z
  if name=="inspect_control_results":
   d=DATA["02"];r=d["report"];counts={}
   for lang,e in r["results"].items():
    counts[lang]={"compatible_union_presence":e["compatible"]["compatible_union"]["presence_mismatches"],"scalar_AB_presence":e["conflict"]["conflict_recursive_AB"]["presence_mismatches"],"scalar_BA_presence":e["conflict"]["conflict_recursive_BA"]["presence_mismatches"],"version_union_presence":e["version"]["version_union"]["presence_mismatches"],"version_union_raw_outputs":e["version"]["version_union"]["raw_output_mismatches"]}
   positives=[]
   if any(v["scalar_AB_presence"] or v["scalar_BA_presence"] for v in counts.values()):positives.append("scalar")
   if any(v["version_union_raw_outputs"] for v in counts.values()):positives.append("version")
   z={"status":"succeeded","verified_artifact":True,"run_id":d["receipt"]["run_id"],"report_sha256":d["receipt"]["files"]["report.json"],"observations":r["observations"],"counts":counts,"positive_cases":positives,"scope":r["limits"],"next":"Inspect exact discrepancy for each positive case; no new jobs."}
   self.done.add("control");self.observe(z);return z
  if name=="verify_provenance":
   self.done.add("provenance")
   return {"status":"succeeded","verified_artifact":True,"experiments":{k:{"run_id":v["receipt"]["run_id"],"pin":v["receipt"]["pin"],"artifact_digest":v["receipt"]["digest"],"report_sha256":v["receipt"]["files"]["report.json"],"manifest_sha256":v["receipt"]["files"]["manifest.json"],"protocol_sha256":v["report"]["protocol_sha256"],"manifest_entries":len(v["manifest"]),"donor_shards":sum(x["path"].startswith("src/technologies/") for x in v["manifest"]),"merge_source":[x for x in v["manifest"] if x["repo"]=="jakubkoje/wappalyzerpy" and x["path"]=="src/wappalyzer_pure/sync_data.py"]} for k,v in DATA.items()},"scope":"Retained artifact and source identity, not upstream re-acquisition."}
  if name=="collect_merge_source":
   self.source=merge_source();self.done.add("source");return self.source
  if name=="validate_merge_citation":
   if not self.source:return blocked("Collect merge source first; use delivered ref.")
   if not isinstance(args["ref"],str):return blocked("Use exact string ref.")
   z=console(["invoke"],{"version":1,"operation":"resolve_citations","evidence_id":H,"view":"contiguous","citations":[{"ref":args["ref"]}]})
   if z.get("all_valid") and z.get("citations"):self.done.add("citation")
   return z
  if name=="inspect_counterexample":
   # Exact known read-only operation is admitted even if not disclosed.
   case=args["case"];r=DATA["02"]["report"];out={}
   if case not in ("scalar","version"):return blocked("Use scalar or version.")
   for lang,e in r["results"].items():
    out[lang]={m:e["conflict"]["conflict_recursive_"+m]["first_presence"] for m in ("AB","BA")} if case=="scalar" else e["version"]["version_union"]["first_raw"]
   if not all(out.values()):return {"status":"unavailable","reason":"No recorded witness."}
   self.witnesses.add(case);return {"status":"succeeded","case":case,"verified_artifact":True,"run_id":DATA["02"]["receipt"]["run_id"],"witnesses":out,"scope":"Actual passive detector outputs on synthetic observations."}
  raise AssertionError(name)
def tests():
 s=Session("state");assert "inspect_counterexample" not in s.active
 d=s.invoke("inspect_donor_results",{});assert all(v["union"]==0 for v in d["comparison_counts"].values()) and not s.events
 base={"verified_artifact":True,"run_id":DATA["02"]["receipt"]["run_id"],"report_sha256":DATA["02"]["receipt"]["files"]["report.json"],"positive_cases":["scalar"]}
 for bad in (dict(base,verified_artifact=False),dict(base,run_id=0),dict(base,report_sha256="0"*64)):
  s.observe(bad);assert not s.events
 c=s.invoke("inspect_control_results",{});assert set(c["positive_cases"])=={"scalar","version"} and len(s.events)==1
 s.invoke("inspect_control_results",{});assert len(s.events)==1
 assert all(s.invoke("inspect_counterexample",{"case":k})["status"]=="succeeded" for k in ("scalar","version"))
 q=Session("state");assert q.invoke("inspect_counterexample",{"case":"scalar"})["status"]=="succeeded" and not q.events
 q.invoke("discover_relevant",{"include":"discrepancy"});assert len(q.events)==1
 assert q.invoke("anything_else",{})["status"]=="blocked"
 z=s.invoke("collect_merge_source",{});assert s.invoke("validate_merge_citation",{"ref":z["result"]["spans"][0]["ref"]})["all_valid"]
 print(json.dumps({"status":"passed","negative_positive":True,"foreign_unverified_wrong_digest_denied":True,"replay_no_duplicate":True,"explicit_discovery":True,"disclosure_not_authority":True,"live_source_citation":True,"events":s.events}))
if __name__=="__main__":tests()
