"""Independent bounded scheduling and protocol oracle; exact actual actor receipts."""
import pathlib,itertools,json,re,sys,hashlib
out=pathlib.Path(sys.argv[1]);src=out/"actor_probe.erl"
lines=(out/"runtime.log").read_text().splitlines()
def seq(s):return s.strip("[]").split(",") if s!="[]" else []
def read_int_or_atom(s):return int(s) if re.fullmatch(r"-?\d+",s) else s
actual={};life={};lost=None;owner=None
for line in lines:
    parts=line.split()
    if not parts:continue
    kind=parts[0]
    if kind=="SCHED":
        _,mode,relation,s,results,a,b=parts
        key=(mode,relation,tuple(seq(s)));assert key not in actual
        actual[key]=(tuple(map(read_int_or_atom,seq(results))),int(a),int(b))
    elif kind=="LIFE":
        _,s,results,status,v=parts
        key=tuple(seq(s));assert key not in life
        life[key]=(tuple(seq(results)),status,int(v))
    elif kind=="LOST":lost=tuple(parts[1:])
    elif kind=="OWNER":owner=tuple(parts[1:])
expected={};all_schedules=[]
for s in itertools.permutations(("lr","lw","rr","rw")):
    if s.index("lr")<s.index("lw") and s.index("rr")<s.index("rw"):all_schedules.append(s)
for relation in ("same","distinct"):
    for mode,orders in (("split",all_schedules),("atomic",[("li","ri"),("ri","li")])):
        for order in orders:
            vals=[0,0];local={};ret=[]
            for e in order:
                worker,op=e
                r=0 if worker=="l" or relation=="same" else 1
                if op=="r":local[worker]=vals[r];ret.append(vals[r])
                elif op=="w":vals[r]=local[worker]+1;ret.append("ok")
                else:vals[r]+=1;ret.append("ok")
            expected[mode,relation,order]=(tuple(ret),vals[0],vals[0] if relation=="same" else vals[1])
assert actual==expected,(actual,expected)
# Token lifecycle: first of commit/cancel/fail wins, terminal state irreversible.
expected_life={}
for order in itertools.permutations(("commit","cancel","fail")):
    first=order[0];terminal={"commit":"committed","cancel":"cancelled","fail":"failed"}[first]
    responses=["prepared",terminal]
    for e in order[1:]:
        responses.append("too_late" if terminal=="committed" and e in ("cancel","fail") else terminal)
    responses += [terminal,terminal]
    expected_life[("prepare",*order,"commit","status")]=(tuple(responses),terminal,int(first=="commit"))
assert life==expected_life,(life,expected_life)
assert lost==("committed","committed","too_late","1"),lost
assert owner==("absent","0"),owner
admissions={}
for mode,relation in itertools.product(("atomic","split"),("same","distinct")):
    rows=[(k,v) for k,v in actual.items() if k[:2]==(mode,relation)]
    goal=(2,2) if relation=="same" else (1,1)
    safe=sum(v[1:]==goal for k,v in rows)
    admissions[mode+"_"+relation]={"schedules":len(rows),"correct_final_state":safe,"lost_update":len(rows)-safe,"admit_under_contract":safe==len(rows)}
assert admissions["split_same"]["lost_update"]==4
# Qualification for this specific observation only: final increments and ok
# replies, not read-return traces or elapsed time. Unknown resource/atomicity
# or owner durability is a blocker, not a default grant.
def schedule_admit(resource_relation,atomicity,completion,observation):
    if completion!="total" or observation!="final_state_and_ok":return "withheld"
    if resource_relation=="distinct" and atomicity in ("atomic","split"):return "admit"
    if resource_relation=="same" and atomicity=="atomic":return "admit"
    return "withheld"
negative_controls=[("unknown","atomic","total","final_state_and_ok"),("same","unknown","total","final_state_and_ok"),("distinct","split","may_fail","final_state_and_ok"),("same","atomic","total","chronological_trace")]
assert all(schedule_admit(*x)=="withheld" for x in negative_controls)
report={"actual_schedules":len(actual),"scheduling":admissions,"lifecycle_cases":len(life),"lifecycle_outcomes":{s:sum(v[1]==s for v in life.values()) for s in ("committed","cancelled","failed")},"lost_reply":{"status":lost[0],"retry":lost[1],"cancel":lost[2],"counter":int(lost[3])},"owner_death":{"status":owner[0],"counter":int(owner[1])},"negative_admission_controls":len(negative_controls),"source_sha256":hashlib.sha256(src.read_bytes()).hexdigest(),"scope":"actual BEAM processes, deterministic acknowledged message schedules, volatile actor-owned counter and token ledger, two workers, final state/ok observation; no arbitrary scheduler, crash durability, distributed exactly-once or liveness claim"}
(out/"report.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
