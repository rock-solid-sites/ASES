"""Post-hoc typed witness control, deliberately not a free-form semantic detector.
Only exact admitted AST shapes; unknown shapes return None. No target execution.
"""
import ast,hashlib,json,pathlib,sys,zipfile
P=pathlib.Path;D=P(sys.argv[1])
def norm(x):return ast.dump(x,include_attributes=False)
def expr(s):return norm(ast.parse(s,mode="eval").body)
def stmts(s):return [norm(x) for x in ast.parse(s).body]
def body(n):
    if not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):return None
    b=n.body
    if b and isinstance(b[0],ast.Expr) and isinstance(b[0].value,ast.Constant) and isinstance(b[0].value.value,str):b=b[1:]
    return b
def index(t):
    tree=ast.parse(t);out={}
    def put(k,n):
        if k in out:raise ValueError("duplicate "+k)
        out[k]=n
    for n in tree.body:
        if isinstance(n,ast.ClassDef):
            for x in n.body:
                if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)):put(n.name+"."+x.name,x)
                if isinstance(x,ast.AnnAssign) and isinstance(x.target,ast.Name):put(n.name+"."+x.target.id,x)
        if isinstance(n,ast.ImportFrom):
            for x in n.names:
                if (x.asname or x.name)=="urlencode":put("@import:urlencode",(n.level,n.module,x.name))
    return out
def known_body(n,forms):
    b=body(n)
    if b is None:return None
    v=[norm(x) for x in b]
    for s,result in forms:
        if v==stmts(s):return result
    return None
def classify(k,i):
    try:
        if k=="validate":
            return known_body(i["Signer.validate"],[(f"try:\n self.unsign(signed_value)\n return True\nexcept {e}:\n return False",e=="BadSignature") for e in ("BadSignature","Exception")])
        if k=="rotation":
            d=body(i["Signer.derive_key"]);v=body(i["Signer.verify_signature"])
            if d is None or v is None:return None
            ifs=[x for x in d if isinstance(x,ast.If) and norm(x.test)==expr("secret_key is None")]
            loops=[x for x in v if isinstance(x,ast.For) and isinstance(x.target,ast.Name) and x.target.id=="secret_key" and isinstance(x.target.ctx,ast.Store)]
            if len(ifs)!=1 or len(loops)!=1:return None
            if [norm(x) for x in ifs[0].body]!=stmts("secret_key = self.secret_keys[-1]"):return None
            it=norm(loops[0].iter)
            return True if it==expr("reversed(self.secret_keys)") else False if it==expr("self.secret_keys") else None
        if k=="digest":
            n=i["Signer.default_digest_method"]
            if not isinstance(n,ast.AnnAssign):return None
            v=norm(n.value)
            return True if v==expr("staticmethod(hashlib.sha1)") else False if v==expr("staticmethod(_lazy_sha1)") else None
        if k=="add":
            return known_body(i["QueryParams.add"],[("q = QueryParams()\nq._dict = dict(self._dict)\nq._dict[str(key)] = q.get_list(key) + [primitive_value_to_str(value)]\nreturn q",True)])
        if k=="merge":
            return known_body(i["QueryParams.merge"],[(f"q = QueryParams(params)\nq._dict = {{{x}}}\nreturn q",ok) for x,ok in [("**self._dict, **q._dict",True),("**q._dict, **self._dict",False)]])
        if k=="url-add":
            return known_body(i["URL.copy_add_param"],[(f"return self.copy_with(params=self.params.{m}(key, value))",m=="add") for m in ("add","set")])
        if k=="encoding":
            n=i["QueryParams.__str__"];imp=i["@import:urlencode"]
            b=body(n)
            if b is None or len(b)!=1 or not isinstance(b[0],ast.Return):return None
            a=b[0].value
            if not isinstance(a,ast.Call) or norm(a.func)!=expr("urlencode") or [norm(x) for x in a.args]!=[expr("self.multi_items()")]:return None
            if imp not in ((0,"urllib.parse","urlencode"),(1,"_urlparse","urlencode")):return None
            if not a.keywords:return imp==(0,"urllib.parse","urlencode")
            if len(a.keywords)==1 and a.keywords[0].arg=="safe" and norm(a.keywords[0].value)==expr("URLENCODE_SAFE"):return False
            return None
    except (KeyError,TypeError,AttributeError):return None
    return None
with zipfile.ZipFile(D/"inputs.zip") as z:
    h=json.loads(z.read("prepared.json"));texts={k:z.read(k+".txt").decode() for k in h["sources"]}
    for k,v in texts.items():assert hashlib.sha256(v.encode()).hexdigest()==h["sources"][k]["sha256"]
idx={k:index(v) for k,v in texts.items()}
rows=[]
for r in h["rows"]:
    c=r["id"].split("@")[0];a=classify(c,idx[r["new_source"]])
    rows.append({"id":r["id"],"label":a,"expected":r["new"],"correct":a is not None and a==r["new"],"wrong":a is not None and a!=r["new"]})
# Deliberately out-of-grammar edits (not alternate correctness labels).
controls=[]
for hkey,k,old,new in [
("s3","validate","return True\n        except BadSignature:","return bool(self.unsign(signed_value))\n        except BadSignature:"),
("s3","digest","staticmethod(_lazy_sha1)","staticmethod(custom_digest)"),
("u5","url-add","return self.copy_with(params=self.params.add(key, value))","return self.copy_with(params=custom_add(self.params, key, value))"),
("u5","encoding","return urlencode(self.multi_items())","return custom_encode(self.multi_items())")
]:
    t=texts[hkey];assert old in t
    a=classify(k,index(t.replace(old,new)))
    assert a is None,(k,a)
    controls.append({"claim":k,"abstained":True})
# This is a post-hoc comparator using manually expressed source predicates.
out={"rows":rows,"controls":controls,"correct":sum(x["correct"] for x in rows),"wrong":sum(x["wrong"] for x in rows),"abstain":sum(x["label"] is None for x in rows),"status":"posthoc explicit claim-specific typed witnesses, not automatic scope or proof acquisition"}
assert out["wrong"]==0
(D/"witness-results.json").write_text(json.dumps(out,indent=2))
print(json.dumps({k:v for k,v in out.items() if k!="rows"},indent=2))
