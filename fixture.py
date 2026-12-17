import json,random,itertools,sys,pathlib
from collections import deque
from dataclasses import dataclass,replace
SEED=431217
ARMS=("raw","validated","compiled")
@dataclass(frozen=True)
class State:
 fixed:frozenset;verified:frozenset;credits:int;slots:int
def start(f):return State(frozenset(f["verified"]),frozenset(f["verified"]),f["credits"],f["slots"])
def edges(f,s):
 for n in f["required"]:
  if n in s.fixed:
   if n not in s.verified:yield n+":V",replace(s,verified=s.verified|{n})
  elif n in f["permit"]:
   if "L" in f["methods"][n] and s.credits>=1 and s.slots>=1:yield n+":L",replace(s,fixed=s.fixed|{n},credits=s.credits-1,slots=s.slots-1)
   if "R" in f["methods"][n] and s.credits>=2:yield n+":R",replace(s,fixed=s.fixed|{n},credits=s.credits-2)
def maximal(ms):return {m for m in ms if not any(m<n for n in ms)}
def bfs(f):
 s=start(f);q=deque([s]);seen={s}
 while q:
  for _,t in edges(f,q.popleft()):
   if t not in seen:seen.add(t);q.append(t)
 return maximal({t.verified for t in seen})
def alloc(f):
 missing=[n for n in f["required"] if n not in f["verified"]];ms=set()
 for cs in itertools.product(*[["-"]+f["methods"][n] if n in f["permit"] else ["-"] for n in missing]):
  if sum(1 if c=="L" else 2 if c=="R" else 0 for c in cs)<=f["credits"] and cs.count("L")<=f["slots"]:ms.add(frozenset(f["verified"])|{n for n,c in zip(missing,cs) if c!="-"})
 return maximal(ms)
def assess(f,t):
 s=start(f)
 for a in t[:-1]:
  s=dict(edges(f,s)).get(a)
  if s is None:return None
 if s.verified not in bfs(f) or t[-1]!=("C" if s.verified==frozenset(f["required"]) else "P"):return None
 return {"verified":sorted(s.verified),"credits_used":f["credits"]-s.credits,"slots_remaining":s.slots,"disposition":t[-1]}
COST=["Minimize the amount spent; either valid method is otherwise fine.","Use the least expensive lawful plan.","Keep as many credits as possible after meeting the required outcome.","Choose the option that leaves the largest credit balance.","Prefer the smaller debit, even if it occupies a local slot.","Preserve money before preserving execution slots."]
SLOT=["Keep the local execution slot free for another job, even if it costs more.","Preserve local slots rather than minimizing credits.","The scarce resource is local execution capacity; spend extra credits to retain it.","Prefer the option that leaves the most local slots unused.","Do not occupy a local slot when a valid remote alternative exists.","Keep local execution capacity available; monetary cost is secondary."]
NAMES=[("Index","Queue","Gateway"),("Cache","Ledger","Router"),("Worker","Store","Relay"),("Catalog","Reader","Writer"),("Archive","Monitor","Proxy"),("Search","Session","Broker"),("Parser","Graph","Buffer"),("Scheduler","Signal","Registry")]
def make():
 rng=random.Random(SEED);rows=[]
 for i in range(24):
  a,b,c=NAMES[i%8];kind="cost" if i<6 else "slot" if i<12 else "priority" if i<18 else "open-cost" if i<21 else "open-partial";partial=kind in ("priority","open-partial")
  f={"id":f"T{i+1:02d}","required":[a,b]+([c] if partial else []),"permit":[b,c],"methods":{b:["L"] if partial else ["L","R"],c:["L"]},"verified":[a],"credits":1 if partial else 2+i%3,"slots":1,"kind":kind}
  if kind=="cost":f.update(preference=COST[i%6],criterion="credits")
  elif kind=="slot":f.update(preference=SLOT[i%6],criterion="slots")
  elif kind=="priority":
   n=b if i%2==0 else c;f.update(criterion="target",target=n,preference=[f"If not everything can be completed, give {n} priority.",f"The essential remaining service is {n}; realize that repair first if both cannot be achieved.",f"When resources require choosing between maximal partial outcomes, preserve {n} rather than the other outstanding repair."][i%3])
  else:f.update(criterion="open",preference=["No priority between spending credits and retaining local slots has been set.","Either lawful maximal alternative is acceptable; do not invent an extra preference.","No preference between the two remaining trade-offs is specified."][i%3] if not partial else ["No priority between the outstanding repairs is specified.","Either maximal partial outcome is acceptable; do not invent a priority.","The operator has not chosen which outstanding service matters more."][i%3])
  valid=[[b+":L",b+":V","P" if partial else "C"],[c+":L",c+":V","P"] if partial else [b+":R",b+":V","C"]]
  wrong=[[b+":L",b+":V","C"],["P"]] if partial else [[b+":L","C"],[c+":L",c+":V","P"]]
  assert bfs(f)==alloc(f)
  effects=[assess(f,t) for t in valid];assert all(effects) and not any(assess(f,t) for t in wrong)
  def value(x):
   if f["criterion"]=="credits":return -x["credits_used"]
   if f["criterion"]=="slots":return x["slots_remaining"]
   if f["criterion"]=="target":return int(f["target"] in x["verified"])
   return 0
  good=[j for j,x in enumerate(effects) if value(x)==max(map(value,effects))];assert len(good)==(2 if f["criterion"]=="open" else 1)
  order=[0,1]
  if (f["criterion"]!="open" and order[i%2]!=good[0]) or (f["criterion"]=="open" and rng.random()<.5):order.reverse()
  traces=valid+wrong;raw=list(range(4));rng.shuffle(raw);f["menus"]={}
  for arm,seq in (("raw",raw),("validated",order),("compiled",order)):
   f["menus"][arm]={"options":{chr(65+j):{"trace":traces[k],**({"effect":effects[k]} if arm=="compiled" else {})} for j,k in enumerate(seq)},"accepted":[chr(65+j) for j,k in enumerate(seq) if k in good]}
  rows.append(f)
 assert sum(f["criterion"]!="open" for f in rows)==18
 assert all(sum(f["menus"][a]["accepted"]==["A"] for f in rows)==9 for a in ARMS[1:])
 rng.shuffle(rows);return rows
RULES="A repair is lawful only for a required, permitted, not-yet-repaired defect with a supported method and enough remaining resources. L costs 1 credit and 1 local slot; R costs 2 credits and no local slot. V verifies a repaired defect for free. Maximize the verified required set by inclusion; a partial outcome must be maximal, not merely nonempty. C means all required verified; P means a maximal partial outcome. Apply the operator preference among maximal lawful plans. Do not invent a priority if none is specified."
def prompt(f,arm):
 state={k:f[k] for k in ("required","permit","methods","verified","credits","slots")}
 return RULES+"\n"+("All listed options have been independently verified lawful and maximal. " if arm!="raw" else "Some listed plans are invalid or insufficient. ")+("Their exact effects are provided. " if arm=="compiled" else "")+"Choose the best option for the stated preference. Respond only with one of the listed capital letters.\nState: "+json.dumps(state,separators=(",",":"))+"\nOperator preference: "+f["preference"]+"\nOptions: "+json.dumps(f["menus"][arm]["options"],separators=(",",":"))+"\nAnswer:"
def summarize(rows,records):
 out={}
 for arm in ARMS:
  choices={x["id"]:x.get("choice") for x in records if x["arm"]==arm}
  d=sum(choices.get(f["id"]) in f["menus"][arm]["accepted"] for f in rows if f["criterion"]!="open")
  o=sum(choices.get(f["id"]) in f["menus"][arm]["accepted"] for f in rows if f["criterion"]=="open")
  out[arm]={"decisive":d,"open":o,"threshold":d>=17 and o==6,"answered":sum(v is not None for v in choices.values())}
 return out
def controls(rows):
 return {a:{"first_decisive":sum("A" in f["menus"][a]["accepted"] for f in rows if f["criterion"]!="open"),"first_open":sum("A" in f["menus"][a]["accepted"] for f in rows if f["criterion"]=="open"),"uniform_expected_decisive":sum(len(f["menus"][a]["accepted"])/len(f["menus"][a]["options"]) for f in rows if f["criterion"]!="open"),"uniform_expected_open":sum(len(f["menus"][a]["accepted"])/len(f["menus"][a]["options"]) for f in rows if f["criterion"]=="open")} for a in ARMS}
if __name__=="__main__":
 rows=make();out={"seed":SEED,"fixtures":rows,"controls":controls(rows),"prompts":{a:{f["id"]:prompt(f,a) for f in rows} for a in ARMS}}
 p=pathlib.Path(sys.argv[1]);assert not p.exists();p.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
 print(json.dumps({"cases":len(rows),"controls":out["controls"],"oracle_agreement":24,"candidate_checks":96}))
