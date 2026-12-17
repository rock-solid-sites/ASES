import json, pathlib, hashlib, sys
from collections import Counter
root=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from fixture import assess, bfs, alloc
base=(root/'frozen.json').read_bytes()
assert hashlib.sha256(base).hexdigest()=='6d0ec60567a1e9dfaccaf00e26887a36c6e4d7277cb69f8e872ea1febbc465aa'
data=json.loads(base)
rows=[]
for f in data['fixtures']:
    menu=f['menus']['compiled']
    assert bfs(f)==alloc(f)
    for item in menu['options'].values(): assert assess(f,item['trace'])==item['effect']
    typed={'credits':{'objective':'minimize','field':'credits_used'},'slots':{'objective':'maximize','field':'slots_remaining'},'target':{'objective':'contains','field':'verified','value':f.get('target')},'open':{'objective':'indifferent'}}[f['criterion']]
    def value(item):
        e=item['effect']; c=f['criterion']
        return -e['credits_used'] if c=='credits' else e['slots_remaining'] if c=='slots' else int(f['target'] in e['verified']) if c=='target' else 0
    scores={k:value(v) for k,v in menu['options'].items()}
    assert sorted(menu['accepted'])==sorted(k for k,v in scores.items() if v==max(scores.values()))
    old=data['prompts']['compiled'][f['id']]
    prefix,tail=old.split('\nOperator preference: ',1)
    natural,options=tail.split('\nOptions: ',1)
    assert natural==f['preference'] and options.endswith('\nAnswer:')
    old_options=json.loads(options[:-len('\nAnswer:')]);assert old_options==menu['options']
    for pref in ('natural','typed'):
        for mapping in ('original','swapped'):
            semantic={'A':'A','B':'B'} if mapping=='original' else {'A':'B','B':'A'}
            for order in ('AB','BA'):
                opts={k:old_options[semantic[k]] for k in order}
                accepted=sorted(k for k in order if semantic[k] in menu['accepted'])
                p=prefix+'\nOperator preference: '+(natural if pref=='natural' else json.dumps(typed,separators=(',',':')))+'\nOptions: '+json.dumps(opts,separators=(',',':'))+'\nAnswer:'
                reuse=(pref,mapping,order)==('natural','original','AB')
                if reuse: assert p==old
                rows.append({'id':f['id'],'kind':f['kind'],'criterion':f['criterion'],'pref':pref,'mapping':mapping,'order':order,'semantic':semantic,'accepted':accepted,'prompt':p,'reuse':reuse})
assert len(rows)==192 and sum(r['reuse'] for r in rows)==24
for pref in ('natural','typed'):
 for mapping in ('original','swapped'):
  for order in ('AB','BA'):
   rs=[r for r in rows if (r['pref'],r['mapping'],r['order'])==(pref,mapping,order)]
   assert len(rs)==24 and Counter(tuple(r['accepted']) for r in rs)=={('A',):9,('B',):9,('A','B'):6}
out={'source_fixture_sha256':hashlib.sha256(base).hexdigest(),'seed':441217,'rows':rows}
p=root/'phase44'/'frozen.json'
assert not p.exists()
p.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('verified 192 conditions; 24 exact original prompts; 168 fresh per model',hashlib.sha256(p.read_bytes()).hexdigest())
