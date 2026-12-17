import ast,copy,json,os
from pathlib import Path
from candidates import load_case,inventory,adaptive,selected,metrics,update,encode,verify,contiguous
from expansion import expand
from expansion_worker import sha
def must(ok,why):
    if not ok:raise ValueError(why)
def target_ranges(path,files,idx,t):
    if "class" not in t:
        nodes=idx.get(path,[])
    else:
        a=ast.parse("\n".join(files[path]["lines"]))
        classes=[n for n in a.body if isinstance(n,ast.ClassDef) and n.name==t["class"]]
        must(len(classes)==1,"class missing or ambiguous")
        nodes=[{"name":n.name,"start":min([n.lineno]+[d.lineno for d in n.decorator_list]),"end":n.end_lineno} for n in classes[0].body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
    out={}
    for name in t["symbols"]:
        matches=[n for n in nodes if n["name"]==name]
        if len(matches)>1 and "class" in t:
            # Explicitly distinguish overload declarations from concrete body.
            a=ast.parse("\n".join(files[path]["lines"]))
            cls=next(n for n in a.body if isinstance(n,ast.ClassDef) and n.name==t["class"])
            bodies=[n for n in cls.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name and not any(isinstance(d,ast.Name) and d.id=="overload" or isinstance(d,ast.Attribute) and d.attr=="overload" for d in n.decorator_list)]
            if len(bodies)==1:
                n=bodies[0];matches=[{"name":name,"start":min([n.lineno]+[d.lineno for d in n.decorator_list]),"end":n.end_lineno}]
        must(len(matches)==1,"ambiguous or missing "+name)
        n=matches[0];out[name]=[n["start"],n["end"]]
    return out
def cov(p,path,ranges):
    ls=selected(p).get(path,set())
    return {k:{"covered":len(ls&set(range(a-1,b))),"total":b-a+1,"complete":set(range(a-1,b))<=ls} for k,(a,b) in ranges.items()}
def main():
    root=Path.cwd();pr=json.loads((root/"protocol.json").read_text());targets=json.loads((root/"targets.json").read_text());manifest=json.loads((root/"manifest.json").read_text())
    out=Path(os.environ["RUNNER_TEMP"])/"holdout-results";out.mkdir()
    result={"protocol_sha256":sha((root/"protocol.json").read_bytes()),"targets_sha256":sha((root/"targets.json").read_bytes()),"cases":{}}
    for c in manifest:
        cid=c["id"];p,store,_=load_case(c);files=store["files"];idx=inventory(files);t=targets[cid];path=t["path"];ranges=target_ranges(path,files,idx,t)
        # Oracle is fixed by predeclared syntax targets and literal checks, not selected evidence.
        target_lines=set(i for a,b in ranges.values() for i in range(a-1,b))
        checks=[]
        for phrase in t["checks"]:
            lines=[i+1 for i in sorted(target_lines) if phrase in files[path]["lines"][i]]
            checks.append({"phrase":phrase,"oracle_lines":lines,"available":bool(lines)})
        valid=[(path,x["phrase"]) for x in checks if x["available"]]
        q=adaptive(p,files,idx,pr["cap"])
        row={"baseline":metrics(p,idx,valid),"adaptive":metrics(q,idx,valid),"targets":ranges,"baseline_target_coverage":cov(p,path,ranges),"adaptive_target_coverage":cov(q,path,ranges),"preserved":all(v<=selected(q).get(k,set()) for k,v in selected(p).items()),"oracle_checks":checks,"expansions":{}}
        for name,packet in (("base",p),("adaptive",q)):
            (out/(cid+"-"+name+".json")).write_bytes(encode(packet))
        # Generate exact candidate deltas using the existing EvidenceSession, external source store.
        # Each is independent against the original parent; no wider scope or hidden oracle in prompt.
        for name,(a,b) in ranges.items():
            try:
                d,merged=expand(p,store,{"path":path,"start":a,"end":b},8192)
                full=copy.deepcopy(d);full["spans"]=contiguous(files[path]["lines"],set(range(a-1,b)));full["view"]="contiguous"
                full["evidence_rule"]="Complete requested range, including previously delivered lines; other source unknown."
                must(len(encode(full))<=8192,"contiguous result exceeds budget")
                for variant,obj in (("delta",d),("contiguous",full)):
                    (out/(cid+"-"+name+"-"+variant+".json")).write_bytes(encode(obj))
                row["expansions"][name]={"status":d["status"],"added_lines":d["added_lines"],"delta_bytes":len(encode(d)),"contiguous_bytes":len(encode(full)),"complete_requested_range":d["complete_requested_range"],"target_coverage_after":cov(merged,path,ranges)}
            except (ValueError,AssertionError) as e:
                row["expansions"][name]={"status":"blocked","reason":str(e)}
        result["cases"][cid]=row
    (out/"report.json").write_bytes(encode(result));print(json.dumps(result))
    with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("out="+str(out)+"\n")
if __name__=="__main__":main()
