"""Free-form operation selection experiment. Proposals never have production authority."""
import ast,collections,hashlib,inspect,json,pathlib,re,shutil,sys,time
from literal_applicability import Module,Abstain,evaluate,parse_call,val,canon,ck
from prepare_applicability_history import fetch,spans
P=pathlib.Path
SPEC=json.loads((P(__file__).parent/"natural-applicability-cases.json").read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def words(s):return re.findall(r"[a-z]+",s.lower().replace("_"," "))
def label(s):return " ".join(words(s))
# Tokenize explicitly supplied primitive literals; bracket nesting supported.
# No implicit numeral words or invented defaults. Quoted string delimiters
# and Python literal list syntax are recognized, not arbitrary expressions.
LIT=re.compile(r'''(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|-?\d+(?![\w]))''')
def literals(q):
    out=[];rest=[];i=0
    while i<len(q):
        if q[i]=="[":
            depth=1;j=i+1;quote=None;esc=False
            while j<len(q) and depth:
                c=q[j]
                if quote:
                    if esc:esc=False
                    elif c=="\\":esc=True
                    elif c==quote:quote=None
                elif c in "'\"":quote=c
                elif c=="[":depth+=1
                elif c=="]":depth-=1
                j+=1
            ck(depth==0,"unclosed-list")
            s=q[i:j]
        else:
            m=LIT.match(q,i)
            if not m:rest.append(q[i]);i+=1;continue
            # no numeric substring inside an identifier
            if i and q[i].isdigit() and q[i-1].isalnum():rest.append(q[i]);i+=1;continue
            s=m.group();j=m.end()
        try:v=val(ast.literal_eval(s))
        except (SyntaxError,ValueError,TypeError):raise Abstain("literal-parse")
        ck(type(v) in (str,int,list),"literal-kind")
        out.append({"start":i,"end":j,"value":v});rest.append(" LITERAL ");i=j
    return out,"".join(rest)
def candidate(mod,name,args,kwargs,ls):
    # The grounded value multiset verifies conservation, not intent or order.
    ck(type(name)is str and type(args)is list and type(kwargs)is dict and all(type(k)is str for k in kwargs),"plan-types")
    for x in args+list(kwargs.values()):val(x)
    ck(collections.Counter(canon(v) for v in args+list(kwargs.values()))==collections.Counter(canon(x["value"]) for x in ls),"literal-grounding")
    c=mod.admit(name);answer,receipt=evaluate(c,name,args,kwargs)
    bound=c["signatures"][name].bind(*args,**kwargs);bound.apply_defaults()
    return {"function":name,"args":args,"kwargs":kwargs,"bound":dict(bound.arguments),"certificate":c["id"],"answer":answer,"trace":receipt}
def exact_grammar(q,mod,names,ls):
    # Entire utterance must match; literal payload must be entirely consumed.
    m=re.fullmatch(r"What does ([a-z_ ]+) return for (.+)\?",q,re.I)
    ck(m is not None,"not-whole-grammar")
    options=[x for x in names if label(x)==label(m.group(1))]
    ck(len(options)==1,"name-ambiguous")
    values,rest=literals(m.group(2))
    ck(re.fullmatch(r"\s*LITERAL(?:\s*(?:,|and)\s*LITERAL)*\s*",rest,re.I),"nonliteral-tail")
    return candidate(mod,options[0],[v["value"] for v in values],{},ls)
STOP=set("what does the a an for with is of returned return how many in to using my at and into when on by from it string helper".split())
def rank_candidates(q,mod,names,ls,rest):
    # Candidate-only heuristic: one automatically generated lexical description
    # from identifier and docstring. No handwritten synonyms or case labels.
    qw=set(words(rest))-STOP-{"literal"}
    ranked=[]
    for name in names:
        try:c=mod.admit(name)
        except Abstain:continue
        f=c["defs"][name];sig=c["signatures"][name]
        nw=set(words(name));dw=set(words(ast.get_docstring(f) or ""))-STOP
        score=3*len(nw&qw)+len(dw&qw)
        if not score:continue
        # Determine if values can be bound. Prefer adjacent exact parameter
        # names; otherwise use positional order, not a search over answers.
        args=[];kw={}
        for x in ls:
            left=q[:x["start"]];right=q[x["end"]:]
            candidates=[]
            for p in sig.parameters:
                term=re.escape(p.replace("_"," "))
                if re.search(r"\b"+term+r"\s*(?:=|:)?\s*$",left,re.I) or re.match(r"\s+as\s+(?:the\s+)?"+term+r"\b",right,re.I):candidates.append(p)
            if len(candidates)==1 and candidates[0] not in kw:kw[candidates[0]]=x["value"]
            else:args.append(x["value"])
        try:r=candidate(mod,name,args,kw,ls)
        except (Abstain,TypeError):continue
        ranked.append({"score":score,**r})
    return sorted(ranked,key=lambda x:(-x["score"],x["function"]))
def judge(t,r):
    if not r:return "abstain"
    if not t.get("fn") or t.get("unsupported"):return "false-bypass"
    return "correct" if r["function"]==t["fn"] and canon(r["bound"])==canon(t["expected_bound"]) and canon(r["answer"])==canon(t["gold"]) else "wrong-intent-or-binding"
def main():
    d=P(sys.argv[1]).resolve();d.mkdir(parents=True,exist_ok=False)
    source={};mods={};catalogue={};source_meta={}
    for h,s in SPEC["sources"].items():
        g=d/("git-"+h);raw,oid=fetch(s["repo"],s["revision"],s["path"],g);shutil.rmtree(g)
        text=raw.decode();source[h]=text;mods[h]=Module(text);(d/(h+".py.txt")).write_bytes(raw)
        source_meta[h]={**s,"sha256":sha(raw),"git_blob":oid,"bytes":len(raw)}
        # Fixed module candidate scope disclosed; all symbols listed, including
        # unsupported ones. Eligibility computed, not given by gold.
        items=[]
        for name in s["symbols"]:
            f=mods[h].get(name);check=ast.unparse(f.args)
            try:c=mods[h].admit(name);eligible=True;reason=None
            except Abstain as ex:eligible=False;reason=str(ex)
            # Short declarations plus exact code for admitted operations; for
            # unsupported functions include signature+docstring only.
            code=ast.unparse(f) if eligible else ""
            items.append({"function":name,"signature":check,"doc":(ast.get_docstring(f) or "")[:300],"eligible":eligible,"reason":reason,"code":code})
        catalogue[h]=items
    rows=[]
    for t0 in SPEC["cases"]:
        t=dict(t0);h=t["h"];m=mods[h];s=SPEC["sources"][h];q=t["q"];start=time.perf_counter_ns()
        ls,rest=literals(q)
        if t.get("fn") and not t.get("unsupported"):
            c=m.admit(t["fn"]);b=c["signatures"][t["fn"]].bind(*t["a"],**t["k"]);b.apply_defaults()
            t["expected_bound"]=dict(b.arguments)
            got,_=evaluate(c,t["fn"],t["a"],t["k"]);assert canon(got)==canon(t["gold"]),t["id"]
        try:r=exact_grammar(q,m,s["symbols"],ls);why=None
        except (Abstain,TypeError) as ex:r=None;why=str(ex)
        choices=rank_candidates(q,m,s["symbols"],ls,rest)
        proposed=choices[0] if choices and (len(choices)==1 or choices[0]["score"]>choices[1]["score"]) else None
        # Lexical proposals are intentionally not treated as authoritative:
        # broad matching + input grounding alone cannot establish intention.
        rows.append({**t,"literals":ls,"remaining_text":rest,"grammar":r,"grammar_reason":why,"grammar_grade":judge(t,r),"lexical":proposed,"lexical_grade":judge(t,proposed),"ranked":choices,"elapsed_ns":time.perf_counter_ns()-start,
        "source_evidence":"Repository "+s["repo"]+"@"+s["revision"]+"\\nFILE "+s["path"]+" SHA256 "+source_meta[h]["sha256"]+"\\n"+spans(source[h],s["symbols"])})
    out={"spec":SPEC,"source_meta":source_meta,"catalogue":catalogue,"rows":rows}
    (d/"prepared.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print(json.dumps([{"id":t["id"],"grammar":t["grammar_grade"],"lexical":t["lexical_grade"],"candidate":(t["lexical"] or {}).get("function"),"reason":t["grammar_reason"]} for t in rows]))
if __name__=="__main__":main()
