import json,pathlib,sys,time,hashlib,inspect,random
import torch,transformers
from transformers import AutoTokenizer,AutoModelForCausalLM
here=pathlib.Path(__file__).resolve().parent
model,revision,slug,output=sys.argv[1:];output=pathlib.Path(output)
frozen=(here/'frozen.json').read_bytes();data=json.loads(frozen);rows=data['rows']
prior_path=here.parent/'evidence'/'phase43'/('phase43-'+slug)/'result.json'
prior=json.loads(prior_path.read_text());assert prior['model']==model and prior['revision']==revision and prior['fixture_sha256']==data['source_fixture_sha256']
previous={r['id']:r for r in prior['records'] if r['arm']=='compiled'};assert len(previous)==24
torch.set_num_threads(4);torch.set_num_interop_threads(1);torch.manual_seed(431217)
tok=AutoTokenizer.from_pretrained(model,revision=revision,trust_remote_code=False)
net=AutoModelForCausalLM.from_pretrained(model,revision=revision,trust_remote_code=False,use_safetensors=True,torch_dtype=torch.float32).eval()
labels={c:tok.encode(c,add_special_tokens=False) for c in 'ABCD'}
assert all(len(t)==1 for t in labels.values());labels={c:t[0] for c,t in labels.items()};assert labels==prior['label_token_ids']
rs=list(rows);random.Random(data['seed']).shuffle(rs)
records=[];started=time.monotonic()
for f in rs:
    kw={'tokenize':False,'add_generation_prompt':True}
    if model.startswith('Qwen/Qwen3'):kw['enable_thinking']=False
    rendered=tok.apply_chat_template([{'role':'user','content':f['prompt']}],**kw)
    rh=hashlib.sha256(rendered.encode()).hexdigest()
    ids=tok(rendered,add_special_tokens=False,return_tensors='pt')['input_ids']
    if f['reuse']:
        r=previous[f['id']];assert r['rendered_sha256']==rh and r['input_tokens']==ids.shape[1]
        scores=r['logits'];choice=r['choice'];top=r['unconstrained_top_token']
    else:
        args={'input_ids':ids,'use_cache':False}
        if 'logits_to_keep' in inspect.signature(net.forward).parameters:args['logits_to_keep']=1
        with torch.inference_mode():v=net(**args).logits[0,-1,:].float()
        scores={c:float(v[labels[c]]) for c in 'AB'};choice=max('AB',key=lambda c:scores[c]);top=tok.decode([int(v.argmax())])
    records.append({'id':f['id'],'pref':f['pref'],'mapping':f['mapping'],'order':f['order'],'reused':f['reuse'],'choice':choice,'logits':scores,'unconstrained_top_token':top,'input_tokens':ids.shape[1],'rendered_sha256':rh})
    if len(records)%24==0:print(json.dumps({'model':model,'completed':len(records),'elapsed_s':time.monotonic()-started}),flush=True)
assert len(records)==192 and sum(r['reused'] for r in records)==24 and not output.exists()
output.write_text(json.dumps({'model':model,'revision':revision,'parameters':sum(x.numel() for x in net.parameters()),'fixture_sha256':hashlib.sha256(frozen).hexdigest(),'prior_sha256':hashlib.sha256(prior_path.read_bytes()).hexdigest(),'label_token_ids':labels,'torch':torch.__version__,'transformers':transformers.__version__,'records':records,'elapsed_s':time.monotonic()-started},indent=2)+'\n')
