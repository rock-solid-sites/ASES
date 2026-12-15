"""Prepare pinned public-source history; no source execution."""
import ast,copy,difflib,hashlib,json,pathlib,shutil,sys,time
from discover import source
from fusion_v3 import fused,render
from fusion import encode,verify
P=pathlib.Path
HERE=P(__file__).resolve().parent
S=json.loads((HERE/"persistent-history-cases.json").read_text())
R=S["revisions"];REPO=S["repo"]
MODEL="tiktoken/model.py";REG="tiktoken/registry.py"
SCOPES={"model_tables":(MODEL,["MODEL_PREFIX_TO_ENCODING","MODEL_TO_ENCODING"]),"model_resolver":(MODEL,["encoding_name_for_model"]),"model_wrapper":(MODEL,["encoding_for_model"]),"registry_get":(REG,["get_encoding"]),"registry_find":(REG,["_find_constructors"]),"registry_list":(REG,["list_encoding_names"])}
OLD="""def encoding_name_for_model(model_name: str) -> str:
    encoding_name = None
    if model_name in MODEL_TO_ENCODING:
        encoding_name = MODEL_TO_ENCODING[model_name]
    else:
        for model_prefix, model_encoding_name in MODEL_PREFIX_TO_ENCODING.items():
            if model_name.startswith(model_prefix):
                return model_encoding_name
    if encoding_name is None:
        raise KeyError(f"Could not automatically map {model_name} to a tokeniser. " "Please use \x60tiktoken.get_encoding\x60 to explicitly get the tokeniser you expect.") from None
    return encoding_name
"""
NEW="""def encoding_name_for_model(model_name: str) -> str:
    if model_name in MODEL_TO_ENCODING:
        return MODEL_TO_ENCODING[model_name]
    for model_prefix, encoding_name in MODEL_PREFIX_TO_ENCODING.items():
        if model_name.startswith(model_prefix):
            return encoding_name
    raise KeyError(f"Could not automatically map {model_name} to a tokeniser. " "Please use \x60tiktoken.get_encoding\x60 to explicitly get the tokeniser you expect.") from None
"""
def sha(x):return hashlib.sha256(x).hexdigest()
def node_name(n):
    if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name):return n.target.id
    return getattr(n,"name",None)
def shape(n):
    n=copy.deepcopy(n)
    if n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):n.body.pop(0)
    return ast.dump(n,include_attributes=False)
def facts_for(f):
    # Exact, narrowly admitted AST shapes; no imported code is executed.
    t=ast.parse("\n".join(f["lines"]))
    expected=["MODEL_PREFIX_TO_ENCODING","MODEL_TO_ENCODING","encoding_name_for_model","encoding_for_model"]
    assert len(t.body)==7 and all(isinstance(x,ast.ImportFrom) for x in t.body[:3])
    assert [node_name(n) for n in t.body[3:]]==expected
    tables=[]
    for n in t.body[3:5]:
        assert isinstance(n,ast.AnnAssign) and isinstance(n.value,ast.Dict)
        keys=[ast.literal_eval(k) for k in n.value.keys];values=[ast.literal_eval(v) for v in n.value.values]
        assert len(keys)==len(set(keys)) and all(type(x)is str for x in keys+values)
        tables.append(dict(zip(keys,values)))
    sig=shape(t.body[5]);matches=[i for i,x in enumerate([OLD,NEW]) if sig==shape(ast.parse(x).body[0])]
    assert len(matches)==1,"unrecognized resolver; no static facts"
    return {"source_hash":f["sha256"],"algorithm":"literal-tables-exact-shape-v1","shape":matches[0],"prefix":tables[0],"exact":tables[1]}
def resolve(f,name):
    if name in f["exact"]:return f["exact"][name],{"kind":"exact","key":name}
    for p,v in f["prefix"].items():
        if name.startswith(p):return v,{"kind":"first-prefix","key":p}
    return "KeyError",{"kind":"closed-negative","exact_absent":True,"all_prefixes_checked":len(f["prefix"])}
def numbered(p,f,spans=None):
    lines=f["lines"]
    spans=spans or [(1,len(lines))]
    return "\n".join([f"FILE {p} SHA256 {f['sha256']}"]+[f"SPAN {a}-{b}\n"+"\n".join(f"{i}\t{lines[i-1]}" for i in range(a,b+1)) for a,b in spans])
def spans_for(files,scope):
    p,names=SCOPES[scope]
    nodes={node_name(n):n for n in ast.parse("\n".join(files[p]["lines"])).body}
    return p,[(min([nodes[n].lineno]+[x.lineno for x in getattr(nodes[n],"decorator_list",[])]),nodes[n].end_lineno) for n in names]
def focused(files,scopes):
    by={}
    for scope in scopes:
        p,sp=spans_for(files,scope);by.setdefault(p,[]).extend(sp)
    return "\n\n".join(numbered(p,files[p],sorted(set(sp))) for p,sp in by.items())
def full(files,paths):
    return "\n\n".join(numbered(p,files[p]) for p in sorted(paths))
def patch(old,new,paths):
    out=[]
    for p in sorted(paths):
        a,b=old[p],new[p]
        if a["sha256"]!=b["sha256"]:
            diff="\n".join(difflib.unified_diff(a["lines"],b["lines"],fromfile=p+" OLD",tofile=p+" NEW",lineterm=""))
            assert diff
            out.append("Superseding patch for "+p+"; old SHA256 "+a["sha256"]+"; new SHA256 "+b["sha256"]+"\n"+diff)
    return "\n".join(out) or "No change to previously admitted file content (exact SHA256 identity verified)."
def main():
    o=P(sys.argv[1]).resolve();o.mkdir(parents=True,exist_ok=False)
    fs=[];metadata=[]
    start=time.perf_counter()
    for j,rev in enumerate(R):
        d=o/("git-"+str(j))
        t=time.perf_counter();inv,files,total=source(REPO,rev,d);shutil.rmtree(d)
        fs.append(files)
        metadata.append({"revision":rev,"files":len(files),"source_bytes":total,"acquisition_seconds":time.perf_counter()-t,"scoped_hashes":{p:files[p]["sha256"] for p in [MODEL,REG]},"inventory":inv})
    assert fs[0][MODEL]["sha256"]!=fs[1][MODEL]["sha256"]==fs[2][MODEL]["sha256"]
    assert len({f[REG]["sha256"] for f in fs})==1
    # Negative discriminator: change one executable resolver operation.
    bad=copy.deepcopy(fs[1][MODEL]);bad["lines"]=[l.replace("model_name.startswith(model_prefix)","model_name.endswith(model_prefix)") for l in bad["lines"]]
    try:facts_for(bad)
    except AssertionError:pass
    else:raise AssertionError("changed resolver was admitted")
    facts={};memo={};records=[];oldrev=None;admitted_files=set();admitted_scopes=set();admitted_fact_hash=None
    for task in S["tasks"]:
        j=task["rev"];f=fs[j];rev=R[j];scopes=task["scopes"];paths={SCOPES[x][0] for x in scopes};q=task["question"]
        header=f"Repository {REPO}@{rev}. Current question: {q}"
        revnote=""
        if oldrev is not None and oldrev!=j:
            revnote="\nRevision changed. Old evidence is superseded where patched. "+patch(fs[oldrev],f,admitted_files)
        newpaths=paths-admitted_files;newscopes=[x for x in scopes if x not in admitted_scopes]
        fp=header+revnote+("\nNew complete files:\n"+full(f,newpaths) if newpaths else "\nUse admitted current file evidence.")
        cp=header+revnote+("\nNew scoped evidence:\n"+focused(f,newscopes) if newscopes else "\nUse admitted current scoped evidence.")
        fresh=header+"\n"+focused(f,scopes)
        t=time.perf_counter();p,audit=fused(f,q,REPO,rev,"",16384);verify(p,f);dt=time.perf_counter()-t
        (o/(task["id"]+"-fusion.json")).write_bytes(encode(p))
        current=f[MODEL]["sha256"];prev=admitted_fact_hash;invalidated=prev is not None and prev!=current
        computed={};proofs=[];fact_cache="not-needed"
        if task["lookup"]:
            if current in facts:fact_cache="hit"
            else:facts[current]=facts_for(f[MODEL]);fact_cache="built"
            admitted_fact_hash=current
            for name in task["lookup"]:
                key=(current,name);hit=key in memo
                if not hit:memo[key]=resolve(facts[current],name)
                value,why=memo[key];computed[name]=value
                proofs.append({"name":name,"value":value,"witness":why,"reused":hit,"source_hash":current})
            assert all(computed[k]==task["gold"][k] for k in computed),"independent frozen expected value mismatch"
        # Facts are valid only for literal lookup with unmodified mappings.
        ftext=header+"\nVerified static lookup facts (exact scoped source hash "+current+"; assuming unmodified module mappings): "+json.dumps(computed)
        remaining=[x for x in scopes if x not in ("model_tables","model_resolver")]
        if remaining:ftext+="\n"+focused(f,remaining)
        if not computed:ftext=fresh
        records.append({"id":task["id"],"revision":rev,"question":q,"gold":task["gold"],"closed":task["closed"],
          "inputs":{"full-persistent":fp,"focus-persistent":cp,"fusion-fresh":render(p),"focus-fresh":fresh,"facts-fresh":ftext},
          "repair_full":header+"\n"+full(f,paths),"facts":computed,"fact_receipt":{"cache":fact_cache,"invalidated_prior":invalidated,"proofs":proofs,"scope":"literal strings and admitted static table/resolver shapes only"},"fusion_bytes":len(encode(p)),"fusion_seconds":dt,"fusion_audit":audit})
        admitted_files|=paths;admitted_scopes.update(scopes);oldrev=j
    (o/"history.json").write_text(json.dumps({"spec":S,"revisions":metadata,"steps":records,"prep_seconds":time.perf_counter()-start,"negative_shape_control":"passed","fact_builds":len(facts),"unique_name_evaluations":len(memo)},ensure_ascii=False,indent=2))
    (o/"scoped-source.json").write_text(json.dumps([{p:f[p] for p in [MODEL,REG]} for f in fs],indent=2))
    print(json.dumps({"steps":len(records),"fact_builds":len(facts),"evaluations":len(memo),"fact_receipts":[{"id":r["id"],"cache":r["fact_receipt"]["cache"],"invalidated":r["fact_receipt"]["invalidated_prior"],"reused":sum(p["reused"] for p in r["fact_receipt"]["proofs"])} for r in records]}))
if __name__=="__main__":main()
