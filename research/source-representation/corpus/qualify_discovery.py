"""Targeted regression on archived retrieval-flow source: known missing auth boundary.
This is not a blind or independently graded question.
"""
import json,zipfile,time
from pathlib import Path
from discovery_session import DiscoverySession,selected,sha
from fusion import encode,hits,verify
from run import dump
HERE=Path(__file__).resolve().parent
root=HERE/"evidence/holdout-adaptive-20261215"
name="fusion-holdout-retrieval-flow"
digests={n:h.removeprefix("sha256:") for _,h,n in (l.split("\t") for l in (root/"artifacts.tsv").read_text().splitlines())}
bundle=root/(name+".zip");assert sha(bundle.read_bytes())==digests[name]
with zipfile.ZipFile(bundle) as z:
    store=json.loads(z.read("source-store.json"));result=json.loads(z.read("result.json"));packets={b:json.loads(z.read(f"packet-{b}.json")) for b in (8192,16384)}
queries=["incoming HTTP request authentication authorization before the retrieval plugin endpoint","bearer token credentials validation in the server"]
out=[]
for b,packet in packets.items():
    s=DiscoverySession(packet,store)
    initial=hits(s.packet,result["checks"]);before=set(s.ids.values())
    t=time.perf_counter();events=s.search(queries);elapsed=time.perf_counter()-t
    verify(s.packet,s.files)
    after=hits(s.packet,result["checks"])
    report={"budget":b,"initial_hits":initial,"final_hits":after,"new_hits":sorted(set(after)-set(initial)),"initial_catalog":sorted(before),"new_files":sorted(set(s.ids.values())-before),"events":events,"final_bytes":len(encode(s.packet)),"search_seconds":elapsed}
    out.append(report)
    print(json.dumps(report))
dump(Path("discovery-regression.json"),out)
