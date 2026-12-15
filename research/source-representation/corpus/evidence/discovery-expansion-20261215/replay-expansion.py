"""Replay bounded search and prospective citation verification without inference."""
import json,pathlib,sys,zipfile
from discovery_session import DiscoverySession,render,assess,sha
from fusion import encode,hits
P=pathlib.Path;root=P(sys.argv[1]);cases={};results=[]
for row in (root/"artifacts.tsv").read_text().splitlines():
    _,h,name=row.split("\t");p=root/(name+".zip");assert sha(p.read_bytes())==h.removeprefix("sha256:")
    with zipfile.ZipFile(p) as z:
        cases[name.removeprefix("fusion-holdout-")]=({b:json.loads(z.read(f"packet-{b}.json")) for b in (16384,32768)},json.loads(z.read("source-store.json")),json.loads(z.read("result.json"))["checks"])
for p in sorted((root/"responses").glob("*--summary.json")):
    s=json.loads(p.read_text());packets,store,checks=cases[s["case"]]
    initial=packets[32768 if s["arm"]=="static32" else 16384];assert encode(initial)==encode(s["initial_packet"])
    session=DiscoverySession(initial,store);events=[];total_in=total_out=0;elapsed=0;cost=0
    for i,t in enumerate(s["turns"]):
        r=json.loads(p.with_name(p.name.replace("summary.json",f"{i}.json")).read_text());adaptive=s["arm"]=="adaptive16" and i==0
        assert sha(encode(session.packet))==r["packet_sha256"] and sha(render(session,adaptive).encode())==r["prompt_sha256"],p
        if r["status"]=="complete":
            v=assess(r["raw_object"],session,adaptive);assert v==r["validation"],p
            by={}
            for c in v["normalized"]:
                for x in c["citations"]:by.setdefault(x["path"],[]).append({"text":x["quote"]})
            assert hits({"source":[{"path":p,"spans":sp} for p,sp in by.items()]},checks)==t["cited_hits"]
        assert hits(session.packet,checks)==t["packet_hits"]
        if i==0 and s["events"]:events=session.search(r["validation"]["queries"]);assert events==s["events"]
        u=r.get("usage") or {};total_in+=u.get("prompt_tokens",0);total_out+=u.get("completion_tokens",0);elapsed+=r["seconds"];cost+=u.get("cost",0) or 0
    assert encode(session.packet)==encode(s["final_packet"]),p
    last=s["turns"][-1];results.append({"route":s["route"],"case":s["case"],"arm":s["arm"],"turns":len(s["turns"]),"status":last["status"],"checks":len(checks),"initial_hits":len(s["turns"][0]["packet_hits"]),"final_hits":len(last["packet_hits"]),"cited_hits":len(last["cited_hits"]),"valid":last["validation"]["valid"],"citations":last["validation"]["citations"],"valid_citations":last["validation"]["valid_citations"],"input":total_in,"output":total_out,"seconds":elapsed,"reported_cost":cost,"searches":len(events),"new_files":len({e["path"] for q in events for e in q["results"] if e["new_file"]}),"initial_bytes":len(encode(initial)),"final_bytes":len(encode(session.packet)),"search_seconds":s.get("search_seconds",0)})
print(json.dumps(results,indent=2))
