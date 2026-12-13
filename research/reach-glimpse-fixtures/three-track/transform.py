"""Restricted source-to-model bridge for the exact pure forwarding specimen."""
import hashlib,json,pathlib,re,sys,zipfile
archive,root,out=map(pathlib.Path,sys.argv[1:])
expected="55f789bf944f40c9d258f15bc809c6fc4e51b229dd983e300cb4649dee70a0c5"
assert hashlib.sha256(archive.read_bytes()).hexdigest()==expected
variants={n:root/n for n in ("baseline","changed","wrong")}
with zipfile.ZipFile(archive) as z:
    for n in z.namelist():
        if n.startswith("source/") and not n.endswith("/"):
            rel=pathlib.Path(n).relative_to("source")
            for d in variants.values():
                p=d/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
p=variants["baseline"]/"src/fixture.gleam"
src=p.read_text()
left=(variants["baseline"]/"src/left.gleam").read_text()
assert re.search(r"^import left as l$",src,re.M)
assert re.search(r"^pub fn indirect\(f: fn\(Int\) -> Int, x: Int\) -> Int \{ f\(x\) \}$",src,re.M)
constant=int(re.fullmatch(r"pub fn value\(x: Int\) -> Int \{ x \+ (\d+) \}\s*",left).group(1))
needle="pub fn original(x: Int) -> Int { indirect(l.value, x) }"
assert src.count(needle)==1
for name,k in (("changed",constant),("wrong",constant+1)):
    p=variants[name]/"src/fixture.gleam"
    p.write_text(src.replace(needle,f"pub fn original(x: Int) -> Int {{ x + {k} }}"))
# Independently read the transformed source, rather than inserting proof constants from the edit.
def read_constant(d):
    text=(d/"src/fixture.gleam").read_text()
    return int(re.search(r"^pub fn original\(x: Int\) -> Int \{ x \+ (\d+) \}$",text,re.M).group(1))
harness='''import fixture
pub fn main() {
  let assert 11 = fixture.aliased(1)
  let assert 21 = fixture.unqualified(1)
  let assert 31 = fixture.shadow(1)
  let assert 13 = fixture.indirect(fixture.closure(1), 2)
  let assert 7 = fixture.effect_a(7)
  let assert 7 = fixture.effect_b()
  let assert -90 = fixture.original(-100)
  let assert 10 = fixture.original(0)
  let assert 11 = fixture.original(1)
  let assert 9007199254740990 = fixture.original(9007199254740980)
  let assert True = fixture.original(4) == fixture.specialized(4)
  Nil
}
'''
for d in variants.values():(d/"src/verification.gleam").write_text(harness)
def inventory(d):
    return {str(p.relative_to(d)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.rglob("*")) if p.is_file()}
invs={n:inventory(d) for n,d in variants.items()}
for name in ("changed","wrong"):
    a,b=invs["baseline"],invs[name]
    assert set(a)==set(b)
    assert [f for f in a if a[f]!=b[f]]==["src/fixture.gleam"]
out.mkdir(parents=True,exist_ok=True)
(out/"source-identities.json").write_text(json.dumps({"archive_sha256":expected,"inventories":invs,"changed":["src/fixture.gleam"],"verification_frontier":["fixture.original","fixture.indirect","left.value","import left as l"],"observation_scope":"selected runtime assertions on both targets; source-bound proof restricted to unbounded integer addition and total forwarding"},indent=2))
# Model the known pure direct forwarding semantics. The bridge is intentionally
# narrow and checks exact bodies and import declaration above. Not a general translator.
good,bad=read_constant(variants["changed"]),read_constant(variants["wrong"])
(out/"obligations.smt2").write_text(f'''(set-logic QF_LIA)
(set-option :produce-models true)
(declare-const x Int)
(define-fun left_value ((v Int)) Int (+ v {constant}))
(define-fun original ((v Int)) Int (left_value v))
(define-fun transformed ((v Int)) Int (+ v {good}))
(define-fun wrong ((v Int)) Int (+ v {bad}))
(echo "specialization")
(push)
(assert (not (= (original x) (transformed x))))
(check-sat)
(pop)
(echo "wrong_specialization")
(push)
(assert (not (= (original x) (wrong x))))
(check-sat)
(get-value (x))
(pop)
''')
