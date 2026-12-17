import json,pathlib,sys,time,hashlib,inspect
import torch,transformers
from transformers import AutoTokenizer,AutoModelForCausalLM
from fixture import ARMS,summarize
here=pathlib.Path(__file__).resolve().parent
model,revision,output=sys.argv[1:];output=pathlib.Path(output)
frozen=(here/"frozen.json").read_bytes();data=json.loads(frozen);rows=data["fixtures"]
torch.set_num_threads(4);torch.set_num_interop_threads(1);torch.manual_seed(431217)
tok=AutoTokenizer.from_pretrained(model,revision=revision,trust_remote_code=False)
net=AutoModelForCausalLM.from_pretrained(model,revision=revision,trust_remote_code=False,use_safetensors=True,torch_dtype=torch.float32).eval()
labels={c:tok.encode(c,add_special_tokens=False) for c in "ABCD"}
assert all(len(t)==1 for t in labels.values());labels={c:t[0] for c,t in labels.items()};assert len(set(labels.values()))==4
records=[];started=time.monotonic()
for arm in ARMS:
 for f in rows:
  kw={"tokenize":False,"add_generation_prompt":True}
  if model.startswith("Qwen/Qwen3"):kw["enable_thinking"]=False
  rendered=tok.apply_chat_template([{"role":"user","content":data["prompts"][arm][f["id"]]}],**kw)
  ids=tok(rendered,add_special_tokens=False,return_tensors="pt")["input_ids"];opts=list(f["menus"][arm]["options"])
  args={"input_ids":ids,"use_cache":False}
  if "logits_to_keep" in inspect.signature(net.forward).parameters:args["logits_to_keep"]=1
  with torch.inference_mode():v=net(**args).logits[0,-1,:].float()
  scores={c:float(v[labels[c]]) for c in opts};choice=max(opts,key=lambda c:scores[c])
  records.append({"id":f["id"],"arm":arm,"choice":choice,"logits":scores,"unconstrained_top_token":tok.decode([int(v.argmax())]),"input_tokens":ids.shape[1],"rendered_sha256":hashlib.sha256(rendered.encode()).hexdigest()})
 print(json.dumps({"model":model,"completed":arm,"elapsed_s":time.monotonic()-started,"score":summarize(rows,records)[arm]}),flush=True)
result={"model":model,"revision":revision,"parameters":sum(x.numel() for x in net.parameters()),"torch":torch.__version__,"transformers":transformers.__version__,"mode":"forced next-token letter selection, no free generation","label_token_ids":labels,"fixture_sha256":hashlib.sha256(frozen).hexdigest(),"records":records,"summary":summarize(rows,records),"elapsed_s":time.monotonic()-started}
assert len(records)==72 and not output.exists()
output.write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps({k:v for k,v in result.items() if k!="records"}),flush=True)
