import json,pathlib,sys,time,hashlib
import torch,transformers
from transformers import AutoTokenizer,AutoModelForCausalLM
here=pathlib.Path(__file__).resolve().parent
model,revision,output=sys.argv[1:];output=pathlib.Path(output)
raw=(here/'frozen.json').read_bytes();data=json.loads(raw);rows=data['rows']
torch.set_num_threads(4);torch.set_num_interop_threads(1);torch.manual_seed(451217)
tok=AutoTokenizer.from_pretrained(model,revision=revision,trust_remote_code=False)
tok.padding_side='left'
if tok.pad_token_id is None:tok.pad_token=tok.eos_token
net=AutoModelForCausalLM.from_pretrained(model,revision=revision,trust_remote_code=False,use_safetensors=True,torch_dtype=torch.float32).eval()
eos=net.generation_config.eos_token_id
eos=set(eos if isinstance(eos,list) else [eos])
records=[];started=time.monotonic()
for offset in range(0,len(rows),4):
 batch=rows[offset:offset+4];rendered=[]
 for f in batch:
  kw={'tokenize':False,'add_generation_prompt':True}
  if model.startswith('Qwen/Qwen3'):kw['enable_thinking']=False
  rendered.append(tok.apply_chat_template([{'role':'user','content':f['prompt']}],**kw))
 ins=tok(rendered,add_special_tokens=False,padding=True,return_tensors='pt')
 start=time.monotonic()
 with torch.inference_mode():out=net.generate(**ins,do_sample=False,max_new_tokens=64,pad_token_id=tok.pad_token_id,use_cache=True)
 delta=time.monotonic()-start
 for j,f in enumerate(batch):
  seq=out[j,ins['input_ids'].shape[1]:].tolist()
  end=next((k+1 for k,t in enumerate(seq) if t in eos),len(seq))
  seq=seq[:end]
  records.append({'id':f['id'],'text':tok.decode(seq,skip_special_tokens=True),'generated_ids':seq,'input_tokens':int(ins['attention_mask'][j].sum()),'output_tokens':len(seq),'finish':'eos' if seq and seq[-1] in eos else 'length','rendered_sha256':hashlib.sha256(rendered[j].encode()).hexdigest(),'batch_elapsed_s':delta})
 print(json.dumps({'model':model,'completed':len(records),'elapsed_s':time.monotonic()-started}),flush=True)
assert len(records)==40 and not output.exists()
output.write_text(json.dumps({'model':model,'revision':revision,'parameters':sum(x.numel() for x in net.parameters()),'fixture_sha256':hashlib.sha256(raw).hexdigest(),'torch':torch.__version__,'transformers':transformers.__version__,'records':records,'elapsed_s':time.monotonic()-started},indent=2)+'\n')
