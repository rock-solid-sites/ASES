"""Reproducible source-only review packet. No provider/model invocation."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE="19a65762e217e77b613347a93be97e8dad19ea2a"
RUST="ba0d97904e35d79aa76fbe9815c98537df1c29c3"
P="research/resource-solver/specification-first-20261209/"
items=[
 (BASE,"research/resource-solver/checkpoint-20261209/RECONCILIATION.md",None),
 (BASE,"docs/research/Resource Solver Specification Reconciliation 2026-11-02.md",(138,317)),
 (BASE,"skills/current/review-launch/SKILL.md",None),
 (BASE,"docs/methodology/ASES Task-Scoped Information and Handoff Method.md",(138,152)),
 (BASE,P+"DECOMPOSITION.md",None),
 (BASE,"research/provider-registry/LIVE-OBSERVATION-V0.md",None),
 (BASE,"research/resource-solver/reservation-boundary-20261208/RESULTS.md",None),
 (BASE,"research/resource-solver/reservation-boundary-20261208/rust/RESULTS.md",None),
 (RUST,"resource-control/src/lib.rs",(486,681)),
 (RUST,"resource-control/src/lib.rs",(776,834)),
 (RUST,"resource-control/src/lib.rs",(938,1040)),
 (BASE,P+"transaction/RESULTS.md",None),
 (BASE,P+"transaction/composed_experiment.rs",None),
 (BASE,P+"scope/RESULTS.md",None),
 (BASE,P+"scope/scope_experiment.rs",None),
 (BASE,P+"scope/scope_tests.rs",None),
 (BASE,P+"reconciliation/adaptive/RESULTS.md",None),
 (BASE,P+"planner/project-derived/RESULTS.md",None),
 (BASE,P+"planner/frontier/refinement/RESULTS.md",None),
]
q=(ROOT/"QUESTION.txt").read_bytes()
parts=[q];manifest=[]
for rev,path,selection in items:
    b=subprocess.check_output(["git","show",f"{rev}:{path}"])
    lines=b.splitlines(keepends=True)
    start,end=selection or (1,len(lines))
    assert 1<=start<=end<=len(lines),(path,start,end,len(lines))
    excerpt=b"".join(lines[start-1:end])
    manifest.append(dict(revision=rev,path=path,start_line=start,end_line=end,source_sha256=hashlib.sha256(b).hexdigest(),excerpt_sha256=hashlib.sha256(excerpt).hexdigest(),bytes=len(excerpt)))
    parts += [f"\n=== SOURCE {rev}:{path} lines {start}–{end} ===\n".encode(),excerpt,b"\n"]
packet=b"".join(parts)
(ROOT/"packet.txt").write_bytes(packet)
(ROOT/"manifest.json").write_text(json.dumps(dict(question_sha256=hashlib.sha256(q).hexdigest(),packet_sha256=hashlib.sha256(packet).hexdigest(),bytes=len(packet),sources=manifest),indent=2)+"\n")
print(len(items),"source excerpts",len(packet),"bytes",hashlib.sha256(packet).hexdigest())
