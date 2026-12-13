"""Real-module Glimpse differential with explicit root closure, separate from graph authority."""
import hashlib,json,os,pathlib,subprocess,sys,time,zipfile
base=pathlib.Path(__file__).resolve().parents[1]
root=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]).resolve()
root.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
archive=base/"module-scale/evidence/verification.zip"
assert hashlib.sha256(archive.read_bytes()).hexdigest()=="49f369788aa4124607c15ca3f14a6e6a1c00ab93d8ecf99ad9402b9ff430f27f"
with zipfile.ZipFile(archive) as z:
    inv=json.loads(z.read("source-identities.json"))["inventories"]["baseline"]
    for n in z.namelist():
        if n.startswith("baseline-src/") and not n.endswith("/"):
            rel=n.removeprefix("baseline-src/")
            b=z.read(n);assert hashlib.sha256(b).hexdigest()==inv["src/"+rel]
            p=root/"fixture/src"/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
(root/"fixture/gleam.toml").write_text('name = "probe"\nversion = "0.0.0"\n')
runner=root/"runner";(runner/"src").mkdir(parents=True,exist_ok=True)
archive=base/"evidence/glimpse.zip"
assert hashlib.sha256(archive.read_bytes()).hexdigest()=="817e922a79af021d8004315f50d47f9f0c25561ede06e9616833a9fdb1684e7d"
with zipfile.ZipFile(archive) as z:
    for n in ("gleam.toml","src/runner.gleam","src/runner_ffi.erl"):
        b=z.read("glimpse-runner/"+n)
        if n=="src/runner.gleam":
            b=b.replace(b'glimpse.load_package("fixture", load)',b'glimpse.load_package(root_module(), load)')
            b=b.replace(b"pub fn main() {",b'@external(erlang, "runner_ffi", "root_module")\nfn root_module() -> String\npub fn main() {')
        if n=="src/runner_ffi.erl":
            b=b.replace(b"-export([load/1,dump/1]).",b"-export([load/1,dump/1,root_module/0]).")
            b+=b'\nroot_module() -> list_to_binary(os:getenv("ROOT_MODULE")).\n'
        (runner/n).write_bytes(b)
    (runner/"manifest.toml").write_bytes(z.read("glimpse-manifest.toml"))
def run(cmd,cwd,env=None):
    t=time.perf_counter_ns()
    p=subprocess.run(["/usr/bin/time","-f","METRIC %e %M",*cmd],cwd=cwd,env=env,capture_output=True,text=True,timeout=90)
    metric=next(l for l in p.stderr.splitlines() if l.startswith("METRIC "))
    return {"exit":p.returncode,"wall_ms":(time.perf_counter_ns()-t)/1e6,"peak_rss_kib":int(metric.split()[2]),"stdout":p.stdout,"stderr":p.stderr}
setup=run(["gleam","build"],runner)
(out/"setup.json").write_text(json.dumps(setup,indent=2));assert setup["exit"]==0
paths=[str(p) for p in sorted((runner/"build/dev/erlang").glob("*/ebin"))]
assert paths
direct=["erl","-noshell","-pa",*paths,"-eval","runner:main(), halt(0)."]
rows={}
for target in ("erlang","javascript"):
    r=run(["gleam","check","--target",target],root/"fixture")
    assert r["exit"]==0,r
    rows["official_"+target]=r
for name in ("gleam/option","probe","verify"):
    r=run(direct,runner,dict(os.environ,FIXTURE_ROOT=str(root/"fixture/src"),ROOT_MODULE=name))
    rows["glimpse_"+name]=r
    assert r["exit"]==0,r
    assert any(x in r["stdout"].splitlines() for x in ("LOAD_ERROR","ERLANG_OK","ERLANG_ERROR")),r
    (out/"raw.json").write_text(json.dumps(rows,indent=2))
report={k:{"wall_ms":r["wall_ms"],"peak_rss_kib":r["peak_rss_kib"],"markers":[l for l in r["stdout"].splitlines() if l in ("LOAD_ERROR","ERLANG_OK","ERLANG_ERROR","JS_OK","JS_ERROR")]} for k,r in rows.items()}
(out/"summary.json").write_text(json.dumps({"setup_ms":setup["wall_ms"],"results":report,"scope":"Glimpse root import closure vs official package acceptance, detailed outputs retained; not matched work or latency benchmark"},indent=2))
print(json.dumps(report,indent=2))
