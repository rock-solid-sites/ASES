"""Portable source admission: source bytes are data, not executable inputs."""
import hashlib,json,os,re,stat,subprocess,tarfile,zipfile,io
from pathlib import Path,PurePosixPath
from discover import EXT
MAX_FILES=4000
MAX_FILE=512*1024
MAX_TOTAL=40*1024*1024
MAX_ENTRIES=20000
MAX_ARCHIVE=64*1024*1024

def require(ok,why):
    if not ok:raise ValueError(why)
def digest(b):return hashlib.sha256(b).hexdigest()
def encode(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
def path_name(name):
    require(isinstance(name,str) and 0<len(name)<=4096 and not any(ord(c)<32 or ord(c)==127 for c in name) and chr(92) not in name and ":" not in name,"invalid source path")
    p=PurePosixPath(name)
    require(not p.is_absolute() and str(p)==name and all(x not in (".","..",".git") for x in p.parts) and name!=".","unsafe or noncanonical path")
    return name
def eligible(name):return Path(name).suffix.casefold() in EXT
class Collector:
    def __init__(self):self.files={};self.seen=set();self.total=0
    def entry(self,name,size,read):
        path_name(name);require(name not in self.seen,"duplicate path")
        self.seen.add(name);require(len(self.seen)<=MAX_ENTRIES,"too many entries")
        if not eligible(name):return
        require(0<=size<=MAX_FILE and len(self.files)<MAX_FILES and self.total+size<=MAX_TOTAL,"source scope exceeded")
        data=read();require(isinstance(data,bytes) and len(data)==size,"source size mismatch")
        try:text=data.decode("utf-8")
        except UnicodeDecodeError:return
        require(chr(0) not in text,"NUL in admitted text")
        self.files[name]={"sha256":digest(data),"lines":text.splitlines()}
        self.total+=size
    def finish(self,kind,identity,revision=None):
        require(isinstance(identity,str) and 0<len(identity)<=512 and not any(ord(c)<32 for c in identity),"invalid source identity")
        require(bool(self.files),"no eligible source files")
        content=digest(encode(self.files))
        return {"version":1,"kind":kind,"repository":identity,"revision":revision or "sha256:"+content,"content_sha256":content,"files":self.files}
def tree(root,paths,identity):
    """Explicit paths on a trusted, already authorized executor."""
    root=Path(root).resolve(strict=True);require(root.is_dir(),"source root not directory")
    require(isinstance(paths,list) and 0<len(paths)<=MAX_ENTRIES,"explicit paths required")
    c=Collector()
    for name in paths:
        p=root
        for part in PurePosixPath(path_name(name)).parts:
            p=p/part;require(not p.is_symlink(),"symlink outside admitted scope")
        require(p.is_file() and p.resolve().is_relative_to(root),"not a regular file")
        before=p.stat()
        def read():
            with p.open("rb") as f:raw=f.read(MAX_FILE+1)
            after=p.stat()
            require((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns),"working tree changed")
            return raw
        c.entry(name,before.st_size,read)
    return c.finish("working-tree",identity)
def git(repo,revision,identity,paths=None):
    """Exact objects in an admitted local Git repository, SHA-1 or SHA-256."""
    root=Path(repo).resolve(strict=True)
    env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"HOME":"/nonexistent","LANG":"C.UTF-8","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_NO_REPLACE_OBJECTS":"1","GIT_OPTIONAL_LOCKS":"0","GIT_TERMINAL_PROMPT":"0"}
    def g(*a):return subprocess.check_output(["git","-C",str(root),*a],env=env,timeout=90)
    fmt=g("rev-parse","--show-object-format").decode().strip()
    require(fmt in ("sha1","sha256") and isinstance(revision,str) and re.fullmatch("[0-9a-f]{"+("40" if fmt=="sha1" else "64")+"}",revision),"unsupported or non-exact object ID")
    require(g("rev-parse","--verify",revision+"^{commit}").decode().strip()==revision,"revision is not exact commit")
    selected=None if paths is None else set(path_name(p) for p in paths)
    require(paths is None or len(selected)==len(paths),"duplicate selected path")
    rows=g("ls-tree","-rl","-z",revision).split(bytes(1))
    require(len(rows)<=MAX_ENTRIES+1,"too many tree entries")
    c=Collector();found=set()
    for row in rows:
        if not row:continue
        meta,name=row.split(bytes([9]),1);mode,kind,oid,size=meta.split();name=name.decode()
        if selected is not None and name not in selected:continue
        if mode not in (b"100644",b"100755"):
            require(selected is None,"selected path is not a regular Git blob");continue
        found.add(name);n=int(size)
        def read():
            raw=g("cat-file","blob",oid.decode())
            require(hashlib.new(fmt,b"blob "+str(n).encode()+bytes(1)+raw).hexdigest()==oid.decode(),"Git blob digest mismatch")
            return raw
        c.entry(name,n,read)
    require(selected is None or selected==found,"selected path absent")
    return c.finish("git-"+fmt,identity,revision)
def archive(file,expected_sha256,identity):
    """Bounded ZIP or tar; never extract or execute members."""
    p=Path(file);require(p.is_file() and not p.is_symlink() and p.stat().st_size<=MAX_ARCHIVE,"invalid archive")
    with p.open("rb") as f:raw=f.read(MAX_ARCHIVE+1)
    require(len(raw)<=MAX_ARCHIVE and digest(raw)==expected_sha256,"archive digest mismatch")
    c=Collector();seen=set();total=0
    def item(name,size,directory=False):
        nonlocal total
        name=path_name(name.rstrip("/") if directory else name)
        require(name not in seen and len(seen)<MAX_ENTRIES,"duplicate or excessive archive paths")
        seen.add(name);total+=size
        require(0<=size<=MAX_TOTAL and total<=MAX_TOTAL,"archive expanded size exceeded")
        return name
    if zipfile.is_zipfile(io.BytesIO(raw)):
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for e in z.infolist():
                n=item(e.filename,e.file_size,e.is_dir());mode=stat.S_IFMT(e.external_attr>>16)
                require(mode in (0,stat.S_IFREG,stat.S_IFDIR) and not(e.flag_bits&1),"nonregular or encrypted ZIP member")
                if not e.is_dir():
                    def read():
                        with z.open(e) as f:return f.read(MAX_FILE+1)
                    c.entry(n,e.file_size,read)
    else:
        with tarfile.open(fileobj=io.BytesIO(raw),mode="r|*") as z:
            for e in z:
                require(e.isdir() or e.isfile(),"nonregular tar member")
                n=item(e.name,e.size,e.isdir())
                if e.isfile():
                    def read():
                        with z.extractfile(e) as f:return f.read(MAX_FILE+1)
                    c.entry(n,e.size,read)
    return c.finish("archive",identity)
def restore(file,expected_sha256):
    p=Path(file);require(p.stat().st_size<=160*1024*1024,"source store exceeds bound")
    raw=p.read_bytes();require(digest(raw)==expected_sha256,"store artifact digest mismatch")
    o=json.loads(raw)
    require(set(o)=={"version","kind","repository","revision","content_sha256","files"} and o["version"]==1,"invalid store schema")
    require(isinstance(o["files"],dict) and 0<len(o["files"])<=MAX_FILES,"invalid store scope")
    total=0
    for name,f in o["files"].items():
        path_name(name);require(eligible(name) and set(f)=={"sha256","lines"} and re.fullmatch("[0-9a-f]{64}",f["sha256"]) and isinstance(f["lines"],list) and all(isinstance(x,str) and chr(0) not in x for x in f["lines"]),"invalid retained file")
        total+=len(encode(f["lines"]));require(total<=160*1024*1024,"retained store expanded size exceeded")
    require(digest(encode(o["files"]))==o["content_sha256"],"store content digest mismatch")
    return o
