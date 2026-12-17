import sys,pathlib,json,subprocess,hashlib,time
from fixture import ARMS,summarize
p=pathlib.Path(__file__).resolve().parent
model=sys.argv[1];provider=sys.argv[2];data=json.loads((p/"frozen.json").read_text());rows=data["fixtures"]
out=p/("hosted-"+model.split("/")[-1].replace(":","-"));out.mkdir(exist_ok=False)
if provider=="kilo" and model=="upstage/solar-mini-4-5-free":api="https://ai-gateway.kilo.ai/api/v1";auth=[]
elif provider=="openrouter" and model=="liquid/lfm-3-1.7b:free":
 api="https://openrouter.ai/api/v1";auth=["--variable","%OPENROUTER_API_KEY","--expand-header","Authorization: Bearer {{OPENROUTER_API_KEY}}"]
 k=json.loads(subprocess.check_output(["curl","-fsS","--max-time","15",*auth,api+"/key"]))["data"]
 if not(k["is_free_tier"] and k["limit"]==0 and k["limit_remaining"]==0):raise RuntimeError("free admission failed")
else:raise RuntimeError("unregistered route")
records=[];receipts=[]
for arm in ARMS:
 for offset in range(0,len(rows),4):
  cases=rows[offset:offset+4];stem=out/f"{arm}-{offset//4}"
  cat=json.loads(subprocess.check_output(["curl","-fsS","--max-time","12",api+"/models"]))
  m=next((x for x in cat["data"] if x["id"]==model),None)
  if m is None or any(float(m["pricing"][k])!=0 for k in ("prompt","completion")):raise RuntimeError("free model unavailable")
  stem.with_suffix(".catalog.json").write_text(json.dumps(m))
  prompt="Answer these independent four cases. Return ONLY one JSON object mapping exact case IDs to one offered capital-letter choice per case. The JSON mapping format overrides each individual instruction to respond with a letter.\n"+"\n\n".join(f["id"]+"\n"+data["prompts"][arm][f["id"]] for f in cases)
  req={"model":model,"messages":[{"role":"user","content":prompt}],"stream":False,"max_tokens":4096}
  if provider=="openrouter":req["provider"]={"allow_fallbacks":False,"max_price":{"prompt":0,"completion":0}}
  if "response_format" in m.get("supported_parameters",[]):req["response_format"]={"type":"json_object"}
  stem.with_suffix(".request.json").write_text(json.dumps(req))
  started=time.monotonic();r=subprocess.run(["curl","-sS","--max-time","180",*auth,"-o",str(stem.with_suffix(".response.json")),"-w","%{http_code}",api+"/chat/completions","-H","Content-Type: application/json","--data-binary","@"+str(stem.with_suffix(".request.json"))],capture_output=True,text=True)
  stem.with_suffix(".http").write_text(r.stdout);row={"arm":arm,"batch":offset//4,"http":r.stdout,"elapsed_s":time.monotonic()-started,"transport":r.returncode}
  choices={}
  if not r.returncode:
   x=json.loads(stem.with_suffix(".response.json").read_text());c=(x.get("choices") or [{}])[0];content=c.get("message",{}).get("content")
   row.update({"id":x.get("id"),"model":x.get("model"),"usage":x.get("usage"),"finish":c.get("finish_reason"),"error_code":(x.get("error") or {}).get("code")})
   if r.stdout=="200" and x.get("model")==model and c.get("finish_reason")=="stop" and isinstance(content,str):
    try:
     obj=json.loads(content)
     if isinstance(obj,dict) and set(obj)=={f["id"] for f in cases}:choices=obj
    except ValueError:pass
  receipts.append(row)
  for f in cases:
   v=choices.get(f["id"]);records.append({"id":f["id"],"arm":arm,"choice":v if isinstance(v,str) and v in f["menus"][arm]["options"] else None})
  print(json.dumps(row),flush=True)
result={"model":model,"provider":provider,"records":records,"receipts":receipts,"summary":summarize(rows,records),"fixture_sha256":hashlib.sha256((p/"frozen.json").read_bytes()).hexdigest()}
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result["summary"]),flush=True)
