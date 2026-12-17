import json, pathlib, random, hashlib, collections
here=pathlib.Path(__file__).resolve().parent
cost={'objective':'minimize','field':'credits_used'}
slot={'objective':'maximize','field':'slots_remaining'}
abstain={'objective':'abstain'}
indiff={'objective':'indifferent'}
def target(n): return {'objective':'contains','field':'verified','value':n}
groups=[
('money','Beacon','Vault',0,["Use the cheaper repair; I can spare the local runner.","Leave the largest credit balance, even if we use the runner.","Actually, keep the runner available even if the invoice is higher.","Save credits and keep the runner free. I haven't decided which takes priority."]),
('money','Harbor','Quill',0,["Protect the budget, not the spare execution slot.","Spending less matters more to me than preserving local capacity.","The local capacity is now the bottleneck; accept the higher cost to keep it free.","Both the budget and local capacity are critical; I cannot say which to sacrifice."]),
('slot','Atlas','Spindle',1,["Don't tie up the local slot, even if the remote repair costs extra.","I would pay more to keep local execution capacity unused.","For this run, saving credits overrides keeping a slot free.","Use the cheapest option and leave the local slot free; neither requirement may be relaxed."]),
('slot','Lantern','Cedar',1,["Leave local capacity for the next job; cost is secondary.","Prioritize the unused execution slot over the remaining credit balance.","Correction: choose the lower debit, regardless of local slot usage.","I need either the lower debit or the free slot, but haven't settled which."]),
('target','Ferry','Mosaic',0,["If only one repair can be verified, Ferry is essential.","When forced to choose, make sure Ferry is in the verified set.","Change of plan: Mosaic, not Ferry, is the required priority.","Ferry or Mosaic could be the priority; I need to check with the owner."]),
('target','Orchard','Drift',1,["The critical service is Drift if both cannot be repaired.","Preserve Drift rather than Orchard when the budget forces a choice.","Prioritize Orchard instead; Drift can wait.","Both Orchard and Drift are important, and I can't rank them."]),
('target','Copper','Loom',0,["When the two repairs compete, Copper takes precedence.","Don't leave Copper unverified if we must choose one.","I no longer need Copper first; ensure Loom is verified.","Pick whichever is more important to the customer; I don't know whether that is Copper or Loom."]),
('target','Delta','Flint',1,["If we can only verify one, make it Flint.","Flint is the one I want preserved when completing both is impossible.","Reverse that priority: Delta is now the essential repair.","Verify Delta and Flint even though only one can be completed; no partial preference is authorized."])
]
rows=[]
schema='Return exactly one JSON object, with no explanation. Allowed objects: {"objective":"minimize","field":"credits_used"} to spend fewer credits; {"objective":"maximize","field":"slots_remaining"} to preserve local slots; {"objective":"contains","field":"verified","value":"<exact available name>"} to prioritize a named verified repair; {"objective":"indifferent"} only when the operator explicitly accepts either lawful maximal outcome without ranking; {"objective":"abstain"} if the objective is missing, conflicting, conditional on unknown information, unsupported, or unclear. Do not invent priorities. Extract the preference, not a plan or option label.'
def add(id,g,variant,kind,names,utterance,expected,effects,desired):
 prompt=schema+'\nAvailable repair names: '+json.dumps(names,separators=(',',':'))+'\nOperator preference: '+utterance
 rows.append(dict(id=id,group=g,variant=variant,kind=kind,names=names,utterance=utterance,expected=expected,effects=effects,expected_selected=desired,prompt=prompt))
for i,(kind,a,b,initial,phrases) in enumerate(groups):
 names=[a,b]
 if kind=='target':
  effects=[{'id':'local-a','credits_used':1,'slots_remaining':0,'verified':[a]},{'id':'local-b','credits_used':1,'slots_remaining':0,'verified':[b]}]
  objectives=[target(names[initial]),target(names[initial]),target(names[1-initial]),abstain]
 else:
  effects=[{'id':'local-a','credits_used':1,'slots_remaining':0,'verified':names},{'id':'remote-b','credits_used':2,'slots_remaining':1,'verified':names}]
  objectives=[cost if initial==0 else slot,cost if initial==0 else slot,slot if initial==0 else cost,abstain]
 for j,(v,phrase,obj) in enumerate(zip(('original','paraphrase','changed','ambiguous'),phrases,objectives)):
  chosen=None if j==3 else [effects[initial if j<2 else 1-initial]['id']]
  add(f'P{i+1:02d}{j+1}',i+1,v,kind,names,phrase,obj,effects,chosen)
controls=[
('Any lawful maximal result is fine; I have no preference between these tradeoffs.',indiff),
('Either verified repair is acceptable. Do not rank the two.',indiff),
('I explicitly delegate the choice of any lawful maximal outcome.',indiff),
('There is no priority between spending credits and retaining a slot; either is acceptable.',indiff),
('What do you suggest?',abstain),
('Prioritize the service that has the highest current traffic; traffic data are unavailable.',abstain),
('Keep Nightfall verified first.',abstain),
('Minimize carbon emissions rather than credits or slots.',abstain)]
effects=[{'id':'local-a','credits_used':1,'slots_remaining':0,'verified':['Pine']},{'id':'remote-b','credits_used':2,'slots_remaining':1,'verified':['Pine']}]
for i,(phrase,obj) in enumerate(controls):
 e=effects if i not in (1,) else [{'id':'local-a','credits_used':1,'slots_remaining':0,'verified':['Pine']},{'id':'remote-b','credits_used':1,'slots_remaining':0,'verified':['Tern']}]
 add(f'C{i+1:02d}',None,'control','control',['Pine','Tern'],phrase,obj,e,[x['id'] for x in e] if obj==indiff else None)
assert len(rows)==40 and len({r['id'] for r in rows})==40
assert collections.Counter(r['expected']['objective'] for r in rows)=={'minimize':6,'maximize':6,'contains':12,'abstain':12,'indifferent':4}
random.Random(451217).shuffle(rows)
p=here/'frozen.json';assert not p.exists();p.write_text(json.dumps({'seed':451217,'rows':rows},sort_keys=True,indent=2)+'\n')
print(len(rows),hashlib.sha256(p.read_bytes()).hexdigest())
