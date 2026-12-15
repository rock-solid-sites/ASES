"""Replay a decision gate policy against archived source packets.
No model calls. Gold checks measure coverage after the decision, not select it.
"""
import json,pathlib,sys,zipfile,tempfile
from discover import source
from decision_gate import evaluate,prompt
from discovery_session import DiscoverySession,sha
from fusion import encode,hits
P=pathlib.Path;root=P(sys.argv[1]);dec=P(sys.argv[2]);out=P(sys.argv[3]);out.mkdir(exist_ok=True)
cases={}
for row in (root/"artifacts.tsv").read_text().splitlines():
    _,h,name=row.split("\t");p=root/(name+".zip");assert sha(p.read_bytes())==h.removeprefix("sha256:")
    with zipfile.ZipFile(p) as z:
        report=json.loads(z.read("result.json"));packets={b:json.loads(z.read(f"packet-{b}.json")) for b in (8192,16384,32768)}
        store=json.loads(z.read("source-store.json")) if "source-store.json" in z.namelist() else None
        cases[report["case"]]=(packets,report["checks"],store)
records=[]
for file in sorted(dec.glob("*.json")):
    r=json.loads(file.read_text());case,b=r["slot"].rsplit("--",1);b=int(b);packets,checks,store=cases[case];p=packets[b]
    assert sha(encode(p))==r["packet_sha256"] and sha(prompt(p).encode())==r["prompt_sha256"]
    if r["status"]=="complete":
        v=evaluate(r["raw_object"],p);assert v==r["decision"]
    else:v={"action":"abstain","queries":[],"refs":0,"valid_refs":0}
    init=hits(p,checks);wider=packets[b*2];events=[];action=v["action"];policy=action;final=p
    if action=="abstain":final=wider;policy="widen"
    elif action=="search":
        if store is None:
            with tempfile.TemporaryDirectory() as td:
                _,files,_=source(p["repository"],p["revision"],P(td)/"source.git")
            store={"repository":p["repository"],"revision":p["revision"],"files":files}
            cases[case]=(packets,checks,store)
        session=DiscoverySession(p,store);events=session.search(v["queries"]);final=session.packet
    u=r.get("usage") or {}
    record={"route":r["route"],"case":case,"budget":b,"status":r["status"],"decision":action,"target":"stop" if len(init)==len(checks) else "search","policy":policy,"initial_hits":init,"wider_hits":hits(wider,checks),"final_hits":hits(final,checks) if final is not None else None,"checks":len(checks),"events":events,"input":u.get("prompt_tokens",0),"output":u.get("completion_tokens",0),"seconds":r["seconds"],"cost":u.get("cost",0),"initial_bytes":len(encode(p)),"final_bytes":len(encode(final)) if final is not None else None}
    records.append(record)
    if final is not None and b==16384 and store is not None:
        (out/(r["route"]+"--"+case+"--packet.json")).write_bytes(encode(final))
(out/"replay.json").write_text(json.dumps(records,indent=2))
print(json.dumps(records))
