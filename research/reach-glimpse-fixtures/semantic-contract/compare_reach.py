"""Join providers by immutable archive + exact byte span; compare bindings, not proof."""
import collections, copy, hashlib, json, pathlib, re, sys, zipfile
from validate import validate
from adapt_phase4 import convert as native_packet, ARCHIVE, REVISION
def require(x,msg):
    if not x: raise ValueError(msg)
def check_inventory(z,raw):
    expected={n.removeprefix("source/src/"):hashlib.sha256(z.read(n)).hexdigest()
              for n in z.namelist() if n.startswith("source/src/") and not n.endswith("/")}
    require(raw.get("source_inventory")==expected,"source inventory mismatch")
    require(raw.get("modules")==sum(n.endswith(".gleam") for n in expected),"module inventory mismatch")
    return expected
def build(archive,reach_json):
    native=native_packet(archive)
    with zipfile.ZipFile(archive) as z:
        refs=json.loads(z.read("native-bindings.json"))
        raw=json.loads(pathlib.Path(reach_json).read_text())
        check_inventory(z,raw)
        def key(r): return (r["file"],r["start"],r["end"])
        calls={key(r):r for r in refs if r["kind"]=="call_target" and "start" in r}
        require(len(calls)==sum(r["kind"]=="call_target" and "start" in r for r in refs),"duplicate native call site")
        reach={}
        rows=[]
        for r in raw["sites"]:
            k=key(r)
            require(k not in reach,"duplicate Reach call site")
            source=z.read("source/src/"+r["file"])
            a,b=r["start"],r["end"]
            require(0<=a<b<=len(source),"invalid source span")
            if r["token"] is not None:
                require(source[a:b].decode("utf-8")==r["token"],"callee text mismatch")
            reach[k]=r
            ev=[{"file":r["file"],"start_byte":a,"end_byte":b,"method":"reach_ir_callee_span"}]
            owner=calls.get(k,{}).get("owner") or "unknown-owner"
            origin=r["file"]+":"+owner+"@"+str(a)
            if r["resolution"] in ("local","imported"):
                require(len(r["targets"])==1,"direct site without unique graph edge")
                target=r["targets"][0]["callee"]
                rows.append({"kind":"direct_call","status":"observed","from":origin,"to":f'{target["module"]}:{target["function"]}/{target["arity"]}',"evidence":ev})
            else:
                require(not r["targets"],"unresolved site has direct graph edge")
                rows.append({"kind":"unknown_target","status":"unresolved","from":origin,"to":None,"evidence":ev,"assumptions":[r["resolution"]]})
        packet=validate({"schema":"ases-semantic-relationships-v0.1","source":native["source"],"provider":{"name":"reach","version":"b4123f70bbb51de7d77019b8964f62e50e36e6ec + archived phase4 patch"},"coverage":{"scope":"Reach tagged IR call sites","complete":False,"limitations":["not exhaustive AST coverage","indirect/record/constructor targets unresolved","archive sha256 "+ARCHIVE]},"relationships":rows})
        require(sum(r["kind"]=="direct_call" for r in rows)==raw["edge_count"],"unaccounted graph edge")
    return native,packet,calls,reach
def compare(calls,reach):
    report=[]
    for k in sorted(calls.keys()|reach.keys()):
        n,r=calls.get(k),reach.get(k)
        found=n["found"] if n else []
        if n is None: status="reach_only"
        elif r is None: status="native_only"
        elif r["resolution"] not in ("local","imported"):
            status="explicit_unknown"
        else:
            t=r["targets"][0]["callee"]
            # Compare compiler declaration module and function name; arity is NOT independently verified.
            matches=[]
            for f in found:
                m=re.match(r"\s*(?:pub\s+)?fn\s+([a-z_][a-z_0-9]*)\s*\(",f["text"])
                if m and f["file"]=="src/"+t["module"]+".gleam" and m.group(1)==t["function"]:
                    matches.append(f)
            status="binding_agrees" if matches else "binding_disagrees"
        report.append({"file":k[0],"start":k[1],"end":k[2],"status":status,"native":n,"reach":r})
    return report
def counts(rows): return dict(collections.Counter(r["status"] for r in rows))
def main(archive,reach_json,out):
    native,packet,calls,reach=build(archive,reach_json)
    require(native["source"]==packet["source"],"snapshot mismatch")
    with zipfile.ZipFile(archive) as z:
        raw=json.loads(pathlib.Path(reach_json).read_text())
        bad=copy.deepcopy(raw)
        file=next(iter(bad["source_inventory"]))
        bad["source_inventory"][file]="0"*64
        try: check_inventory(z,bad)
        except ValueError as exc: require(str(exc)=="source inventory mismatch","wrong rejection")
        else: raise ValueError("different source snapshot accepted")
        missing=copy.deepcopy(raw); del missing["source_inventory"][file]
        try: check_inventory(z,missing)
        except ValueError as exc: require(str(exc)=="source inventory mismatch","wrong rejection")
        else: raise ValueError("missing source inventory entry accepted")
    report=compare(calls,reach)
    c=counts(report)
    agreed=next((k for k in calls.keys()&reach.keys() if any(r["file"]==k[0] and r["start"]==k[1] and r["end"]==k[2] and r["status"]=="binding_agrees" for r in report)),None)
    require(agreed is not None,"no agreed bindings")
    changed=copy.deepcopy(reach)
    changed[agreed]["targets"][0]["callee"]["function"]="not_the_declared_function"
    require(counts(compare(calls,changed)).get("binding_disagrees",0)==c.get("binding_disagrees",0)+1,"mutation disagreement not detected")
    removed=copy.deepcopy(reach); del removed[agreed]
    require(counts(compare(calls,removed)).get("native_only",0)==c.get("native_only",0)+1,"missing site not detected")
    d=pathlib.Path(out)
    for name,data in [("reach-contract.json",packet),("comparison.json",{"counts":c,"rows":report,"controls":{"wrong_target_detected":True,"missing_site_detected":True,"different_source_rejected":True,"incomplete_inventory_rejected":True},"limitation":"agreement is module/name declaration binding only, not arity or invocation proof"})]:
        (d/name).write_text(json.dumps(data,indent=2))
    print(json.dumps(c))
if __name__=="__main__": main(*sys.argv[1:])

