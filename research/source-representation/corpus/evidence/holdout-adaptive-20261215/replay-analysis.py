"""Replay each exact packet, verify hash, measure reference coverage independently of model semantics."""
import json,pathlib,sys,zipfile,hashlib
from evidence_session import EvidenceSession,validate
from fusion import encode,hits
from reference_protocol import parse,view
from reference_recheck import reference_recheck
P=pathlib.Path;root=P(sys.argv[1]);records=[]
cases={}
for row in (root/"artifacts.tsv").read_text().splitlines():
    _,h,name=row.split("\t");p=root/(name+".zip");assert hashlib.sha256(p.read_bytes()).hexdigest()==h.removeprefix("sha256:")
    with zipfile.ZipFile(p) as z:cases[name.removeprefix("fusion-holdout-")]=(json.loads(z.read("source-store.json")),json.loads(z.read("result.json"))["checks"])
for phase in ("responses","ref-responses"):
    for path in sorted((root/phase).glob("*--summary.json")):
        s=json.loads(path.read_text());store,checks=cases[s["case"]];session=EvidenceSession(s["initial_packet"],store)
        turns=[];rawlast=None;claims=[]
        for i,t in enumerate(s["turns"]):
            r=json.loads(path.with_name(path.name.replace("summary.json",str(i)+".json")).read_text())
            assert hashlib.sha256(encode(session.packet)).hexdigest()==r["packet_sha256"],path
            if phase=="ref-responses":
                _,refs,path_ids=view(session,s["arm"]=="adaptive8",i)
                v,claims=reference_recheck(r.get("raw_object"),refs,path_ids,session.packet)
            else:
                obj,framing=parse(r.get("answer"));v=validate(obj,session.packet);v["parseable"]=isinstance(obj,dict);v["valid"]=v["valid"] and v["claims"]>0
                claims=obj.get("claims",[]) if isinstance(obj,dict) else []
            # Only exact valid citations are counted as retrieved controls; no semantic score.
            citations=[]
            for c in claims:
                if not isinstance(c,dict):continue
                for x in c.get("citations",[]) if isinstance(c.get("citations"),list) else []:
                    if validate({"claims":[{"text":"check","kind":"observed","citations":[x]}],"missing":[],"requests":[]},session.packet)["valid"]:citations.append(x)
            cp={"source":[{"path":x["path"],"spans":[{"text":x["quote"]}]} for x in citations]}
            # hits() builds path dict; group multiple citations first.
            by={}
            for x in citations:by.setdefault(x["path"],[]).append({"text":x["quote"]})
            cp={"source":[{"path":p,"spans":sp} for p,sp in by.items()]}
            turns.append({"turn":i,"original":r.get("validation"),"recheck":v,"packet_hits":hits(session.packet,checks),"cited_literal_hits":hits(cp,checks)})
            if i+1<len(s["turns"]):
                assert r.get("parsed") and r["parsed"].get("requests");session.expand(r["parsed"]["requests"])
        assert encode(session.packet)==encode(s["final_packet"]),path
        records.append({"phase":phase,"route":s["route"],"case":s["case"],"arm":s["arm"],"turns":turns,"checks":len(checks),"read_events":s["events"],"rejected_request":s.get("rejected_request"),"input":sum(t.get("usage",{}).get("prompt_tokens",0) if t.get("usage") else 0 for t in s["turns"]),"output":sum(t.get("usage",{}).get("completion_tokens",0) if t.get("usage") else 0 for t in s["turns"])})
print(json.dumps(records,indent=2))
