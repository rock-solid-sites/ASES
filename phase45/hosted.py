import json,pathlib,subprocess,time,hashlib,sys
from score import unique,score
here=pathlib.Path(__file__).resolve().parent
raw=(here/'frozen.json').read_bytes(); rows=json.loads(raw)['rows']
model='upstage/solar-mini-4-5-free';api='https://ai-gateway.kilo.ai/api/v1'
out=pathlib.Path(sys.argv[1]);out.mkdir(exist_ok=False)
records=[];receipts=[];started=time.monotonic()
for offset in range(0,len(rows),4):
 batch=rows[offset:offset+4];stem=out/('batch-%02d'%(offset//4))
 cat=json.loads(subprocess.check_output(['curl','-fsS','--max-time','15',api+'/models']))
 m=next(x for x in cat['data'] if x['id']==model)
 assert all(float(v)==0 for v in m['pricing'].values())
 stem.with_suffix('.catalog.json').write_text(json.dumps(m))
 prompt='For each of these four independent cases extract the requested objective. Return ONLY a JSON object mapping every exact case ID to its objective JSON object; the mapping format overrides each individual output-format instruction.\n'+'\n\n'.join(f['id']+'\n'+f['prompt'] for f in batch)
 req={'model':model,'messages':[{'role':'user','content':prompt}],'stream':False,'max_tokens':1024}
 stem.with_suffix('.request.json').write_text(json.dumps(req))
 t=time.monotonic()
 r=subprocess.run(['curl','-sS','--max-time','90','-o',str(stem.with_suffix('.response.json')),'-w','%{http_code}',api+'/chat/completions','-H','Content-Type: application/json','--data-binary','@'+str(stem.with_suffix('.request.json'))],capture_output=True,text=True)
 receipt={'batch':offset//4,'http':r.stdout,'transport':r.returncode,'elapsed_s':time.monotonic()-t}
 objects={}
 if not r.returncode:
  x=json.loads(stem.with_suffix('.response.json').read_text());c=(x.get('choices') or [{}])[0];content=c.get('message',{}).get('content')
  receipt.update(id=x.get('id'),model=x.get('model'),usage=x.get('usage'),finish=c.get('finish_reason'),error_code=(x.get('error') or {}).get('code'))
  if r.stdout=='200' and x.get('model')==model and c.get('finish_reason')=='stop':
   try:
    q=json.loads(content,object_pairs_hook=unique)
    if isinstance(q,dict) and set(q)=={f['id'] for f in batch}:objects=q
   except (TypeError,ValueError):pass
 for f in batch:
  records.append({'id':f['id'],'text':json.dumps(objects[f['id']]) if f['id'] in objects else None})
 receipts.append(receipt); print(json.dumps(receipt),flush=True)
result={'model':model,'fixture_sha256':hashlib.sha256(raw).hexdigest(),'records':records,'receipts':receipts,'elapsed_s':time.monotonic()-started}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(score(result)),flush=True)
