"""Restricted static interpretation of literal calls. No target import or execution.
Certificates assume ordinary source-defined bindings, not arbitrary runtime state."""
import ast,copy,hashlib,inspect,json,operator
VERSION="literal-subset-v2"
class Abstain(Exception):pass
def ck(v,msg):
    if not v:raise Abstain(msg)
def canon(v):return json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(",",":"))
def digest(v):return hashlib.sha256(canon(v).encode()).hexdigest()
def val(v,d=0):
    ck(d<=5,"depth")
    if type(v) in (str,bytes):ck(len(v)<=4096,"size")
    elif type(v)is int:ck(abs(v)<=10**9,"integer")
    elif type(v) in (list,tuple):
        ck(len(v)<=128,"sequence")
        for a in v:val(a,d+1)
    else:ck(v is None or type(v)is bool,"type")
    return v
def lit(n):
    try:return val(ast.literal_eval(n))
    except (ValueError,TypeError,SyntaxError,RecursionError):raise Abstain("nonliteral")
def body(f):
    b=f.body
    return b[1:] if b and isinstance(b[0],ast.Expr) and isinstance(b[0].value,ast.Constant) and type(b[0].value.value)is str else b
def ident(n):
    if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):return n.name
    if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):return n.targets[0].id
    if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name):return n.target.id
def sig(f):
    a=f.args;ck(not f.decorator_list and not a.vararg and not a.kwarg and not a.posonlyargs,"signature/decorator")
    p=[]
    for i,x in enumerate(a.args):
        j=i-len(a.args)+len(a.defaults);p.append(inspect.Parameter(x.arg,inspect.Parameter.POSITIONAL_OR_KEYWORD,default=lit(a.defaults[j]) if j>=0 else inspect.Parameter.empty))
    for x,d in zip(a.kwonlyargs,a.kw_defaults):p.append(inspect.Parameter(x.arg,inspect.Parameter.KEYWORD_ONLY,default=lit(d) if d is not None else inspect.Parameter.empty))
    return inspect.Signature(p)
BIN={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod}
CMP={ast.Eq:operator.eq,ast.NotEq:operator.ne,ast.Lt:operator.lt,ast.LtE:operator.le,ast.Gt:operator.gt,ast.GtE:operator.ge}
class Module:
    def __init__(self,text):
        ck(len(text.encode())<=524288,"module-size");self.tree=ast.parse(text);self.nodes={};self.bind={}
        for n in self.tree.body:
            k=ident(n)
            if k:self.nodes.setdefault(k,[]).append(n);self.bind[k]=self.bind.get(k,0)+1
            elif isinstance(n,(ast.Import,ast.ImportFrom)):
                for a in n.names:
                    ck(a.name!="*","star-import");k=a.asname or a.name.split(".")[0];self.bind[k]=self.bind.get(k,0)+1
            else:
                for a in ast.walk(n):
                    if isinstance(a,ast.Name) and isinstance(a.ctx,(ast.Store,ast.Del)):self.bind[a.id]=self.bind.get(a.id,0)+1
        self.dynamic={k for n in ast.walk(self.tree) if isinstance(n,(ast.Global,ast.Nonlocal)) for k in n.names}
    def get(self,k):
        ck(self.bind.get(k)==1 and k not in self.dynamic and len(self.nodes.get(k,[]))==1,"unresolved/rebound:"+k);return self.nodes[k][0]
    def admit(self,name):
        defs={};ss={};const={};locals_by_fn={};active=set();builtins=set();methods=set()
        def fn(k):
            ck(k not in active,"recursive")
            if k in defs:return
            ck(len(defs)+len(active)<24,"closure")
            f=self.get(k);ck(isinstance(f,ast.FunctionDef),"not-function");s=sig(f);local=set(s.parameters)
            for n in body(f):
                local.update(x.id for x in ast.walk(n) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store))
            locals_by_fn[k]=local
            active.add(k)
            def e(n):
                if isinstance(n,ast.Constant):val(n.value)
                elif isinstance(n,ast.Name):
                    if n.id not in local:
                        a=self.get(n.id);ck(isinstance(a,(ast.Assign,ast.AnnAssign)),"not-literal-global");v=lit(a.value);ck(type(v) in (int,str,bool) or v is None,"non-scalar-global");const[n.id]=v
                elif isinstance(n,(ast.Tuple,ast.List)):
                    for a in n.elts:e(a)
                elif isinstance(n,ast.UnaryOp):ck(type(n.op) in (ast.Not,ast.USub,ast.UAdd),"unary");e(n.operand)
                elif isinstance(n,ast.BinOp):ck(type(n.op) in BIN,"bin");e(n.left);e(n.right)
                elif isinstance(n,ast.BoolOp):
                    for a in n.values:e(a)
                elif isinstance(n,ast.Compare):
                    ck(all(type(a) in CMP for a in n.ops),"cmp");e(n.left)
                    for a in n.comparators:e(a)
                elif isinstance(n,ast.IfExp):e(n.test);e(n.body);e(n.orelse)
                elif isinstance(n,ast.Subscript):
                    e(n.value)
                    if isinstance(n.slice,ast.Slice):
                        for a in (n.slice.lower,n.slice.upper,n.slice.step):
                            if a is not None:e(a)
                    else:e(n.slice)
                elif isinstance(n,ast.JoinedStr):
                    for a in n.values:
                        if isinstance(a,ast.FormattedValue):ck(a.conversion==-1 and a.format_spec is None,"format");e(a.value)
                        else:ck(isinstance(a,ast.Constant) and type(a.value)is str,"format-literal")
                elif isinstance(n,ast.Call):
                    ck(not any(isinstance(a,ast.Starred) for a in n.args) and all(a.arg is not None for a in n.keywords) and len({a.arg for a in n.keywords})==len(n.keywords),"expansion")
                    if isinstance(n.func,ast.Name):
                        q=n.func.id;ck(q not in local,"local-call")
                        if q in ("len","max"):ck(q not in self.bind and q not in self.dynamic,"shadowed-builtin");builtins.add(q)
                        else:fn(q)
                    elif isinstance(n.func,ast.Attribute):ck(n.func.attr in ("join","encode"),"method:"+n.func.attr);methods.add(n.func.attr);e(n.func.value)
                    else:raise Abstain("dynamic-call")
                    for a in n.args:e(a)
                    for a in n.keywords:e(a.value)
                else:raise Abstain("expression:"+type(n).__name__)
            def st(b):
                for n in b:
                    if isinstance(n,ast.Return):ck(n.value is not None,"bare-return");e(n.value)
                    elif isinstance(n,ast.Assign):ck(len(n.targets)==1 and isinstance(n.targets[0],ast.Name),"assignment");e(n.value)
                    elif isinstance(n,ast.If):e(n.test);st(n.body);st(n.orelse)
                    else:raise Abstain("statement:"+type(n).__name__)
            st(body(f));active.remove(k);defs[k]=f;ss[k]=s
        fn(name)
        desc={"version":VERSION,"entry":name,"functions":{k:ast.dump(v,include_attributes=False) for k,v in sorted(defs.items())},"constants":const,"builtins":sorted(builtins),"methods":sorted(methods)}
        return {"id":digest(desc),"description":desc,"defs":defs,"signatures":ss,"constants":const,"locals":locals_by_fn}
def evaluate(c,name,args,kwargs):
    steps=0;trace=[]
    def tick():
        nonlocal steps;steps+=1;ck(steps<=3000,"steps")
    def invoke(k,a,kw,d):
        ck(d<=12,"call-depth");tick()
        try:b=c["signatures"][k].bind(*a,**kw);b.apply_defaults()
        except TypeError:raise Abstain("argument-binding")
        env={k:val(v) for k,v in b.arguments.items()};trace.append(k)
        def e(n):
            tick()
            if isinstance(n,ast.Constant):r=n.value
            elif isinstance(n,ast.Name):
                ck(n.id in env or (n.id not in c["locals"][k] and n.id in c["constants"]),"unbound-local-or-global");r=env[n.id] if n.id in env else c["constants"][n.id]
            elif isinstance(n,(ast.List,ast.Tuple)):r=(list if isinstance(n,ast.List) else tuple)(e(a) for a in n.elts)
            elif isinstance(n,ast.UnaryOp):
                a=e(n.operand)
                if isinstance(n.op,ast.Not):r=not a
                else:ck(type(a)is int,"unary-type");r=-a if isinstance(n.op,ast.USub) else a
            elif isinstance(n,ast.BinOp):
                a,b=e(n.left),e(n.right)
                ck(type(a)is type(b) and (type(a)is int or (isinstance(n.op,ast.Add) and type(a) in (str,bytes,list,tuple))),"binary-type")
                r=BIN[type(n.op)](a,b)
            elif isinstance(n,ast.BoolOp):
                r=e(n.values[0])
                for a in n.values[1:]:
                    if (isinstance(n.op,ast.And) and not r) or (isinstance(n.op,ast.Or) and r):break
                    r=e(a)
            elif isinstance(n,ast.Compare):
                a=e(n.left);r=True
                for op,node in zip(n.ops,n.comparators):
                    b=e(node)
                    if not isinstance(op,(ast.Eq,ast.NotEq)):ck(type(a)is type(b) and type(a) in (str,int),"order")
                    if not CMP[type(op)](a,b):r=False;break
                    a=b
            elif isinstance(n,ast.IfExp):r=e(n.body if e(n.test) else n.orelse)
            elif isinstance(n,ast.Subscript):
                a=e(n.value);ck(type(a) in (str,bytes,list,tuple),"subscript")
                if isinstance(n.slice,ast.Slice):
                    z=[e(x) if x is not None else None for x in (n.slice.lower,n.slice.upper,n.slice.step)];ck(all(x is None or type(x)is int for x in z) and z[2]!=0,"slice");r=a[slice(*z)]
                else:b=e(n.slice);ck(type(b)is int,"index");r=a[b]
            elif isinstance(n,ast.JoinedStr):
                z=[]
                for a in n.values:
                    if isinstance(a,ast.FormattedValue):
                        v=e(a.value);ck(type(v) in (int,str,bool) or v is None,"format-type");z.append(str(v))
                    else:z.append(a.value)
                r="".join(z)
            elif isinstance(n,ast.Call):
                aa=[e(a) for a in n.args];kw={a.arg:e(a.value) for a in n.keywords}
                if isinstance(n.func,ast.Name):
                    q=n.func.id
                    if q=="len":ck(len(aa)==1 and not kw and type(aa[0]) in (str,bytes,list,tuple),"len");r=len(aa[0])
                    elif q=="max":ck(len(aa)>=1 and not kw and all(type(x)is int for x in aa),"max");r=max(aa)
                    else:r=invoke(q,aa,kw,d+1)
                else:
                    a=e(n.func.value)
                    if n.func.attr=="join":
                        ck(type(a)is str and len(aa)==1 and not kw and type(aa[0]) in (list,tuple) and all(type(x)is str for x in aa[0]),"join")
                        ck(sum(map(len,aa[0]))+max(0,len(aa[0])-1)*len(a)<=4096,"join-size");r=a.join(aa[0])
                    else:ck(type(a)is str and aa==["utf-8"] and not kw,"encode");r=a.encode("utf-8")
            else:raise Abstain("unexpected")
            return val(r)
        def run(b):
            for n in b:
                tick()
                if isinstance(n,ast.Return):return True,e(n.value)
                if isinstance(n,ast.Assign):env[n.targets[0].id]=e(n.value)
                elif isinstance(n,ast.If):
                    done,v=run(n.body if e(n.test) else n.orelse)
                    if done:return True,v
            return False,None
        done,r=run(body(c["defs"][k]));ck(done,"no-return");return r
    try:r=json.loads(canon(invoke(name,[val(x) for x in args],{k:val(v) for k,v in kwargs.items()},0)))
    except (ValueError,TypeError,UnicodeError,OverflowError,IndexError,RecursionError,ZeroDivisionError) as ex:raise Abstain("evaluation:"+type(ex).__name__)
    return r,{"steps":steps,"calls":trace}
def parse_call(s):
    ck(len(s.encode())<=8192,"request-size");label,sep,expr=s.partition(": ");ck(sep and label.isidentifier(),"label")
    try:n=ast.parse(expr,mode="eval").body
    except (ValueError,SyntaxError):raise Abstain("syntax")
    ck(isinstance(n,ast.Call) and isinstance(n.func,ast.Name),"named-call")
    ck(all(not isinstance(a,ast.Starred) for a in n.args) and all(k.arg is not None for k in n.keywords) and len({k.arg for k in n.keywords})==len(n.keywords),"expanded-args")
    return label,n.func.id,[lit(a) for a in n.args],{k.arg:lit(k.value) for k in n.keywords}
