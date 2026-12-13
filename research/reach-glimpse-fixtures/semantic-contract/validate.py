"""Experimental semantic relationship admission; no semantic proof from shape."""
import json, re, sys
KINDS = {
    "direct_call": {"observed", "verified"},
    "reference": {"observed", "verified"},
    "candidate_target": {"candidate"},
    "unknown_target": {"unresolved"},
    "foreign_binding": {"observed", "verified"},
    "effect_operation": {"observed"},
    "effect_dependency": {"candidate", "verified"},
}
def require(condition, message):
    if not condition:
        raise ValueError(message)
def fields(obj, mandatory, optional=()):
    require(isinstance(obj, dict) and set(mandatory) <= obj.keys() <= set(mandatory) | set(optional), "field set")
def nonempty(x):
    return isinstance(x, str) and bool(x.strip())
def validate(packet):
    fields(packet, ("schema","source","provider","coverage","relationships"))
    require(packet["schema"] == "ases-semantic-relationships-v0.1", "schema")
    source = packet["source"]
    fields(source, ("revision","root","target"))
    require(isinstance(source["revision"], str) and re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?",source["revision"]), "immutable revision")
    require(nonempty(source["root"]) and nonempty(source["target"]), "scope identity")
    provider = packet["provider"]
    fields(provider, ("name","version"))
    require(all(nonempty(provider[k]) for k in provider), "provider identity")
    coverage = packet["coverage"]
    fields(coverage, ("scope","complete","limitations"))
    require(nonempty(coverage["scope"]) and type(coverage["complete"]) is bool and isinstance(coverage["limitations"],list) and all(nonempty(x) for x in coverage["limitations"]), "coverage")
    require(coverage["complete"] or coverage["limitations"], "partial scope needs limitations")
    require(isinstance(packet["relationships"], list), "relationships")
    for row in packet["relationships"]:
        fields(row, ("kind","from","to","status","evidence"), ("resource","assumptions"))
        kind, status = row["kind"], row["status"]
        require(isinstance(kind,str) and kind in KINDS and status in KINDS[kind], "relationship/status mismatch")
        require(nonempty(row["from"]), "source identity")
        require(row["to"] is None if kind=="unknown_target" else nonempty(row["to"]), "target identity")
        require(isinstance(row["evidence"],list) and row["evidence"], "missing evidence")
        for ev in row["evidence"]:
            fields(ev, ("file","start_byte","end_byte","method"))
            require(nonempty(ev["file"]) and not ev["file"].startswith("/") and ".." not in ev["file"].split("/") and nonempty(ev["method"]), "source evidence")
            require(type(ev["start_byte"]) is int and type(ev["end_byte"]) is int and 0<=ev["start_byte"]<ev["end_byte"], "span")
        if "assumptions" in row:
            require(isinstance(row["assumptions"],list) and all(nonempty(x) for x in row["assumptions"]), "assumptions")
        if "resource" in row:
            require(row["resource"] is None or nonempty(row["resource"]), "resource")
        if kind=="effect_dependency" and status=="verified":
            require(nonempty(row.get("resource")) and bool(row.get("assumptions")), "verified effect needs resource identity and assumptions")
    return packet
def independence_decision(packet):
    validate(packet)
    # Graph admission is not a proof of independence, even when coverage says complete.
    return "not_established"
if __name__=="__main__":
    validate(json.load(sys.stdin))
    print("valid shape; semantic truth not independently verified")

