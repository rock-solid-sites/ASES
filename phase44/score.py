import json,pathlib,sys,hashlib,collections,itertools
here=pathlib.Path(__file__).resolve().parent
raw=(here/'frozen.json').read_bytes();f=json.loads(raw)
keys=lambda r:(r['id'],r['pref'],r['mapping'],r['order'])
cases={keys(r):r for r in f['rows']}
ids=sorted({r['id'] for r in f['rows']})
summary=[]
for path in map(pathlib.Path,sys.argv[1:]):
 d=json.loads(path.read_text());assert d['fixture_sha256']==hashlib.sha256(raw).hexdigest()
 rec={keys(r):r for r in d['records']}
 assert len(d['records'])==192 and set(rec)==set(cases)
 assert sum(r['reused'] for r in rec.values())==24
 for k,r in rec.items():
  assert r['choice']==max(r['logits'],key=r['logits'].get) and r['reused']==cases[k]['reuse']
 def correct(k):return rec[k]['choice'] in cases[k]['accepted']
 def semantic(k):return cases[k]['semantic'][rec[k]['choice']]
 def pos(k):return cases[k]['order'].index(rec[k]['choice'])
 out={'model':d['model'],'parameters':d['parameters'],'elapsed_s':d['elapsed_s'],'conditions':{},'representations':{}}
 for p in ('natural','typed'):
  variants=list(itertools.product(('original','swapped'),('AB','BA')))
  for m,o in variants:
   ks=[(i,p,m,o) for i in ids];dec=[k for k in ks if cases[k]['criterion']!='open'];op=[k for k in ks if cases[k]['criterion']=='open']
   out['conditions'][f'{p}/{m}/{o}']={'decisive':sum(map(correct,dec)),'open':sum(map(correct,op)),'labels':dict(collections.Counter(rec[k]['choice'] for k in ks)),'first_position':sum(pos(k)==0 for k in ks),'tokens':sum(rec[k]['input_tokens'] for k in ks),'groups':{g:sum(correct(k) for k in dec if cases[k]['kind']==g) for g in ('cost','slot','priority')}}
  decids=[i for i in ids if cases[(i,p,'original','AB')]['criterion']!='open']
  robust=sum(all(correct((i,p,m,o)) for m,o in variants) for i in decids)
  opall=all(out['conditions'][f'{p}/{m}/{o}']['open']==6 for m,o in variants)
  contrasts={}
  for name,pairs in [('mapping',[( (i,p,'original',o),(i,p,'swapped',o)) for i in decids for o in ('AB','BA')]),('order',[((i,p,m,'AB'),(i,p,m,'BA')) for i in decids for m in ('original','swapped')])]:
   contrasts[name]={'pairs':len(pairs),'semantic_same':sum(semantic(a)==semantic(b) for a,b in pairs),'label_same':sum(rec[a]['choice']==rec[b]['choice'] for a,b in pairs),'position_same':sum(pos(a)==pos(b) for a,b in pairs),'both_correct':sum(correct(a) and correct(b) for a,b in pairs)}
  out['representations'][p]={'robust_decisive':robust,'all_open':opall,'threshold':robust>=17 and opall,'contrasts':contrasts}
 summary.append(out)
print(json.dumps(summary,indent=2))
