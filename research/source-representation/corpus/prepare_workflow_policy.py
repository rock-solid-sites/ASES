"""Prepare exact source evidence, reusable syntax ledger, and explicit residual obligations.
Source is parsed only; neither target code nor arbitrary annotation expressions are executed.
"""
import ast,hashlib,json,pathlib,shutil,sys,time
from prepare_applicability_history import fetch
P=pathlib.Path;HERE=P(__file__).resolve().parent
S=json.loads((HERE/"workflow-policy-cases.json").read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"))
def index(text):
    tree=ast.parse(text);nodes={};ledger={}
    for c in tree.body:
        if not isinstance(c,ast.ClassDef):continue
        for n in c.body:
            if not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):continue
            key=c.name+"."+n.name
            if key in nodes:raise ValueError("duplicate method "+key)
            nodes[key]=n
            a=n.args;args=a.posonlyargs+a.args;defaults={x.arg:ast.unparse(v) for x,v in zip(args[len(args)-len(a.defaults):],a.defaults)}
            defaults.update({x.arg:ast.unparse(v) for x,v in zip(a.kwonlyargs,a.kw_defaults) if v is not None})
            # Direct lexical nodes within the method body, not nested defs or dynamic resolution.
            class Walk(ast.NodeVisitor):
                def __init__(self):self.calls=set();self.raises=set()
                def visit_Call(self,x):self.calls.add(ast.unparse(x.func));self.generic_visit(x)
                def visit_Raise(self,x):
                    if x.exc is not None:self.raises.add(ast.unparse(x.exc.func if isinstance(x.exc,ast.Call) else x.exc))
                    self.generic_visit(x)
                def visit_FunctionDef(self,x):pass
                def visit_AsyncFunctionDef(self,x):pass
                def visit_Lambda(self,x):pass
                def visit_ClassDef(self,x):pass
            w=Walk()
            for b in n.body:w.visit(b)
            ledger[key]={"params":[x.arg for x in args+a.kwonlyargs],"defaults":defaults,"kwargs":a.kwarg.arg if a.kwarg else None,"varargs":a.vararg.arg if a.vararg else None,"returns":ast.unparse(n.returns) if n.returns else None,"calls":sorted(w.calls),"raises":sorted(w.raises),"identity":sha(ast.dump(n,include_attributes=False).encode())}
    return nodes,ledger
def spans(text,nodes,syms):
    lines=text.splitlines()
    return "\n\n".join("METHOD "+k+" lines "+str(nodes[k].lineno)+"-"+str(nodes[k].end_lineno)+"\n"+"\n".join(f"{i}\t{lines[i-1]}" for i in range(min([nodes[k].lineno]+[d.lineno for d in nodes[k].decorator_list]),nodes[k].end_lineno+1)) for k in syms)
def main():
    o=P(sys.argv[1]).resolve();o.mkdir(parents=True,exist_ok=False);data={};rows=[]
    for h,r in S["sources"].items():
        root=o/("git-"+h);raw,oid=fetch(r["repo"],r["rev"],r["path"],root);shutil.rmtree(root)
        text=raw.decode();(o/(h+".py.txt")).write_bytes(raw);start=time.perf_counter_ns();nodes,ledger=index(text);elapsed=time.perf_counter_ns()-start
        # All class methods, not a gold-derived retained index.
        data[h]={"source":{**r,"sha256":sha(raw),"git_blob":oid,"bytes":len(raw)},"ledger":ledger,"ledger_bytes":len(canon(ledger).encode()),"build_ns":elapsed}
        for t in S["tasks"]:
            if t["h"]!=h:continue
            exact={key:ledger[method][field] for key,method,field,_ in t["exact"]}
            expected={key:gold for key,method,field,gold in t["exact"]}
            assert canon(exact)==canon(expected),(t["id"],exact,expected)
            evidence=spans(text,nodes,t["symbols"])
            fields="\n".join(f"{key}: {method} {field}" for key,method,field,_ in t["exact"])
            types="params=ordered parameter names (including self; no *args/**kwargs); defaults=explicit default values rendered as Python source; returns=declared return annotation as source; calls=sorted unique syntactic call targets within body (not nested function/class bodies); raises=sorted unique explicit raised exception expressions or constructor targets; kwargs=keyword rest parameter name."
            question=t["question"]+"\nFields:\n"+fields+"\n"+types
            r=t.get("residual")
            if r:question+="\nassessment: choose one option letter:\n"+json.dumps(r["options"],ensure_ascii=False)
            source_header=f"{data[h]['source']['repo']}@{data[h]['source']['rev']} FILE {data[h]['source']['path']}\n"
            direct=question+"\n\n"+source_header+evidence
            residual=(t["question"]+"\nReturn only field assessment, choose one option letter:\n"+json.dumps(r["options"],ensure_ascii=False)+"\n\n"+source_header+evidence) if r else None
            rows.append({**t,"direct_prompt":direct,"residual_prompt":residual,"mechanical":exact,"direct_bytes":len(direct.encode()),"residual_bytes":len(residual.encode()) if residual else 0})
        # Deliberate synthetic relevant and irrelevant edits, not upstream revision claims.
        if h=="signer":
            old="except BadSignature:\n            return False";new="except Exception:\n            return False"
        else:
            old="return self.copy_with(params=self.params.add(key, value))";new="return self.copy_with(params=self.params.set(key, value))"
        assert text.count(old)==1
        changed=text.replace(old,new);_,changed_ledger=index(changed);_,irrelevant=index(text+"\n# unrelated comment for identity control\n")
        assert ledger==irrelevant
        changes=[k for k in ledger if ledger[k]!=changed_ledger[k]]
        assert changes==(["Signer.validate"] if h=="signer" else ["URL.copy_add_param"]),(h,changes)
        data[h]["mutation"]={"synthetic":True,"old":old,"new":new,"changed_methods":changes,"ledger":{k:changed_ledger[k] for k in changes},"source_sha256":sha(changed.encode()),"unrelated_comment_preserves_all":True}
        (o/(h+"-mutated.py.txt")).write_text(changed)
    out={"spec":S,"modules":data,"tasks":rows}
    (o/"prepared.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print(json.dumps({"modules":{k:{"methods":len(v["ledger"]),"ledger_bytes":v["ledger_bytes"],"source_bytes":v["source"]["bytes"],"build_ns":v["build_ns"],"changed":v["mutation"]["changed_methods"]} for k,v in data.items()},"tasks":[{"id":t["id"],"fields":len(t["mechanical"]),"direct_bytes":t["direct_bytes"],"residual_bytes":t["residual_bytes"]} for t in rows]},indent=2))
if __name__=="__main__":main()
