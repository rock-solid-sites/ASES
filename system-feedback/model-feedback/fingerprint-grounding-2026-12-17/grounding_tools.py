from state_tools import *
import copy
CONDITIONS={"A":(False,False),"B":(True,False),"C":(False,True),"D":(True,True)}
PURPOSE={
 "donor":"Establish what was actually selected and compared in the donor-derived experiment.",
 "control":"Establish whether native controls contain discrepancies that require exact witness inspection.",
 "provenance":"Check identity of the retained experiment artifacts and executed source.",
 "source":"Read the actual recursive merge implementation rather than infer its policy from results.",
 "citation":"Verify the exact source attribution after collecting the source.",
 "scalar":"Examine the observed scalar discrepancy rather than guess the output.",
 "version":"Examine the observed version discrepancy rather than guess the output."
}
SEMANTICS={
 "inspect_donor_results":{
  "denominator":"shared_names counts names across the two donor inventories; eligible_names counts names admitted by the selection grammar, not all names. selected_names is the tested subset. observations is the count of pair-specific comparisons per engine and per comparator; datasets is a count of configurations, not additional observations.",
  "reference":"For each selected pair and its own observation, reference presence is whether either independent donor output is nonempty. AB, BA and union compare composed presence against that reference separately.",
  "measure":"comparison_counts gives the count of unequal presence outcomes, not the number of tests. Zero means all tested comparisons matched. baseline_positive_matches and baseline_negative_matches count independent donor detections on their own positive and absent/negative inputs, with explicit trial denominators.",
  "scope":"Empty eligible conflict stratum says the selection rule admitted none, not that conflicting rules are absent or that every possible composition is equivalent. These are projected rules and synthetic observations."
 },
 "inspect_control_results":{
  "denominator":"observations applies separately to each engine and each comparator, not divided between engines. AB and BA are merge argument orders, not engine names.",
  "presence":"A presence mismatch means bool(actual composed output) differs from bool(independent donor A output union independent donor B output). Zero means no unequal outcomes across the tested denominator, not no positive outputs.",
  "raw_output":"A raw output mismatch compares the complete emitted name/version set against the independent donor-output set union. Presence can agree while the raw output differs; no installed-version ground truth is measured."
 },
 "inspect_counterexample":{
  "witness_fields":"Each engine entry is an observation and three actual native outputs: A and B are independent donor outputs in that SAME engine, actual is the composed output. For scalar AB/BA are merge argument orders. Compare actual against set union of A and B. Version labels are competing emitted evidence, not a ranking of ground-truth correctness."
 },
 "verify_provenance":{
  "meaning":"The receipt and manifest identify the retained experiment artifact and source file bytes at the pinned revision. They do not establish a fresh upstream fetch or the truth of a model's conclusion."
 },
 "collect_merge_source":{
  "meaning":"The delivered text is an exact verified span of one pinned file. A source span is evidence for the code in that range, not a full repository or detector proof."
 },
 "validate_merge_citation":{
  "meaning":"A valid reference resolves to the delivered evidence location. It does not assess whether a claim follows from the source."
 }
}
def donor_baselines():
 names=("enthec/webappanalyzer","HTTPArchive/wappalyzer")
 result={}
 for lang,e in DATA["03"]["report"]["results"].items():
  positive=negative=pt=nt=0
  for k,v in e.items():
   t=v["tagged_outputs"]
   for i,donor in enumerate(names):
    label="A" if i==0 else "B"
    positive+=bool(t[k+"-"+label][donor]);pt+=1
    for obs in ("absent","negative"):
     negative+=bool(t[k+"-"+obs][donor]);nt+=1
  result[lang]={"baseline_positive_matches":positive,"baseline_positive_trials":pt,"baseline_negative_matches":negative,"baseline_negative_trials":nt}
 return result
BASELINE=donor_baselines()
class GroundedSession(Session):
 def __init__(self,condition):
  super().__init__("static");self.condition=condition
  self.sem,self.rem=CONDITIONS[condition];self.grounding_events=[];self.positive_cases=set()
 def signature(self):return (tuple(sorted(self.done)),tuple(sorted(self.witnesses)),tuple(sorted(self.positive_cases)))
 def obligations(self):
  done=set(self.done)|set(self.witnesses)
  required=set(("donor","control","provenance","source","citation"))|self.positive_cases
  return done,required
 def invoke(self,name,args):
  before=self.signature()
  result=copy.deepcopy(super().invoke(name,args))
  if name=="inspect_donor_results" and result.get("status")=="succeeded":
   result["independent_baseline_counts"]=BASELINE
  if name=="inspect_control_results" and result.get("status")=="succeeded":
   result.pop("next",None);self.positive_cases.update(result["positive_cases"])
  if self.sem and result.get("status")=="succeeded" and name in SEMANTICS:
   result["measurement_semantics"]=SEMANTICS[name]
  after=self.signature()
  if self.rem and before!=after:
   done,required=self.obligations()
   pending=sorted(required-done)
   result["assignment_grounding"]={
    "objective":"Determine which observable detector information the tested composition preserves, and what remains unproven.",
    "newly_completed":sorted((set(after[0])|set(after[1]))-(set(before[0])|set(before[1]))),
    "remaining_evidence_obligations":[{"item":x,"purpose":PURPOSE[x]} for x in pending],
    "conditional_obligations":"Exact discrepancy checks depend on the observed control results." if "control" not in done else "All observed positive discrepancy cases are included in the outstanding items.",
    "synthesis":"Once evidence obligations are resolved, use the observed facts to answer the assignment; evidence completion is not scientific acceptance.",
    "choice":"These are outstanding objectives, not a required tool order."
   }
   self.grounding_events.append({"operation":name,"newly_completed":result["assignment_grounding"]["newly_completed"],"remaining":pending,"bytes":len(enc(result["assignment_grounding"]))})
  return result
def test():
 # Verify identical underlying result for all four conditions.
 expected=BASELINE
 assert all(v=={"baseline_positive_matches":12,"baseline_positive_trials":12,"baseline_negative_matches":0,"baseline_negative_trials":24} for v in expected.values()),expected
 sessions={c:GroundedSession(c) for c in CONDITIONS}
 ops=[("inspect_donor_results",{}),("inspect_control_results",{}),("inspect_counterexample",{"case":"scalar"}),("inspect_counterexample",{"case":"version"}),("verify_provenance",{}),("collect_merge_source",{})]
 def strip(z):return {k:v for k,v in z.items() if k not in ("measurement_semantics","assignment_grounding")}
 for name,args in ops:
  rows={c:s.invoke(name,args) for c,s in sessions.items()}
  assert all(strip(z)==strip(rows["A"]) for z in rows.values()),name
  assert all(("measurement_semantics" in z)==(c in ("B","D")) for c,z in rows.items())
  assert all(("assignment_grounding" in z)==(c in ("C","D")) for c,z in rows.items())
  assert all(s.active==list(TOOLS) for s in sessions.values())
 ref=sessions["A"].source["result"]["spans"][0]["ref"]
 rows={c:s.invoke("validate_merge_citation",{"ref":ref}) for c,s in sessions.items()}
 assert all(z["all_valid"] and strip(z)==strip(rows["A"]) for z in rows.values())
 for c,s in sessions.items():
  assert s.obligations()[0]==s.obligations()[1]
  repeated=s.invoke("inspect_donor_results",{})
  assert "assignment_grounding" not in repeated
  bad=s.invoke("not_allowed",{})
  assert bad["status"]=="blocked" and "assignment_grounding" not in bad
 print(json.dumps({"status":"passed","conditions":list(CONDITIONS),"same_static_schemas":True,"identical_underlying_results":True,"conditional_obligations":True,"replay_no_reminder":True,"live_citation":True,"baseline":BASELINE,"reminders":{c:len(s.grounding_events) for c,s in sessions.items()}}))
if __name__=="__main__":test()
