"""Prepare exact public stdlib module and its existing tests, plus instrumented client."""
import pathlib,sys,re,hashlib,json,subprocess,shutil
root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
rev="38bd7a182af93976a206361a4bb752e9fa7e9427"
def fetch(path):
    return subprocess.check_output(["curl","-fsSL","https://raw.githubusercontent.com/gleam-lang/stdlib/"+rev+"/"+path])
option=fetch("src/gleam/option.gleam");tests=fetch("test/gleam/option_test.gleam")
assert subprocess.check_output(["git","hash-object","--stdin"],input=option).decode().strip()=="1356dee5f13b6bef29d809e9698ef4334e6bcb33"
names=re.findall(rb"^pub fn (\w+_test)\(\)",tests,re.M)
assert len(names)>=30 and len(set(names))==len(names)
client='''import gleam/option.{type Option, Some, None}
pub fn baseline(o: Option(a), f: fn(a) -> Option(b)) -> Option(b) {
  option.flatten(option.map(o, f))
}
pub fn fused(o: Option(a), f: fn(a) -> Option(b)) -> Option(b) {
  option.then(o, f)
}
@external(erlang, "probe_ffi", "reset")
@external(javascript, "./probe_ffi.mjs", "reset")
fn reset() -> Nil
@external(erlang, "probe_ffi", "record")
@external(javascript, "./probe_ffi.mjs", "record")
fn record(x: Int) -> Int
@external(erlang, "probe_ffi", "count")
@external(javascript, "./probe_ffi.mjs", "count")
fn count() -> Int
pub fn main() {
  reset()
  let assert Some(3) = baseline(Some(2), fn(x) { Some(record(x) + 1) })
  let assert 1 = count()
  reset()
  let assert Some(3) = fused(Some(2), fn(x) { Some(record(x) + 1) })
  let assert 1 = count()
  reset()
  let assert None = baseline(None, fn(x: Int) { Some(record(x)) })
  let assert None = fused(None, fn(x: Int) { Some(record(x)) })
  let assert 0 = count()
  reset()
  let assert None = baseline(Some(2), fn(x) { let _ = record(x) None })
  let assert 1 = count()
  reset()
  let assert None = fused(Some(2), fn(x) { let _ = record(x) None })
  let assert 1 = count()
  let assert Some("x") = fused(Some(1), fn(_) { Some("x") })
  let assert Some("x") = baseline(Some(1), fn(_) { Some("x") })
  Nil
}
'''
# Preserve exact upstream tests, but call them directly from a harness without adding test-framework dependencies.
test_main="import option_test\nimport probe\npub fn main() {\n"+"".join("  option_test."+n.decode()+"()\n" for n in names)+"  probe.main()\n  Nil\n}\n"
ffi_erl="""-module(probe_ffi).
-export([reset/0,record/1,count/0]).
reset() -> erlang:put(probe_count,0), nil.
record(X) -> erlang:put(probe_count,count()+1), X.
count() -> erlang:get(probe_count).
"""
ffi_js="""let n=0;
export function reset(){n=0;return undefined;}
export function record(x){n++;return x;}
export function count(){return n;}
"""
for name in ("baseline","fused","wrong"):
    p=root/name/"src";(p/"gleam").mkdir(parents=True,exist_ok=True)
    (p.parent/"gleam.toml").write_text('name = "probe"\nversion = "0.0.0"\n')
    (p/"gleam/option.gleam").write_bytes(option)
    (p/"option_test.gleam").write_bytes(tests)
    code=client
    if name=="fused":code=code.replace("option.flatten(option.map(o, f))","option.then(o, f)")
    if name=="wrong":code=code.replace("option.flatten(option.map(o, f))","case o { Some(x) -> { let _ = f(x) f(x) } None -> None }")
    (p/"probe.gleam").write_text(code)
    (p/"probe_ffi.erl").write_text(ffi_erl);(p/"probe_ffi.mjs").write_text(ffi_js)
    (p/"verify.gleam").write_text(test_main)
def inventory(d):
    return {str(p.relative_to(d)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.rglob("*")) if p.is_file()}
inv={n:inventory(root/n) for n in ("baseline","fused","wrong")}
assert all([f for f in inv["baseline"] if inv["baseline"][f]!=inv[n][f]]==["src/probe.gleam"] for n in ("fused","wrong"))
(out/"source-identities.json").write_text(json.dumps({"repository":"gleam-lang/stdlib","revision":rev,"module_blob":"1356dee5f13b6bef29d809e9698ef4334e6bcb33","module_sha256":hashlib.sha256(option).hexdigest(),"upstream_tests":len(names),"tests_sha256":hashlib.sha256(tests).hexdigest(),"inventories":inv,"scope":"real option module and unmodified upstream tests; generated client and FFI probes"},indent=2))
shutil.copytree(root/"baseline"/"src",out/"baseline-src")
