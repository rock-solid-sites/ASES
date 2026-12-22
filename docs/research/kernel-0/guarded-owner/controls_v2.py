"""Falsifiers for the revised replay and the case evidence requirements."""
from copy import deepcopy
import json
import sys

from check_trace_v2 import read_cases, replay, validate_case, reply
from check_trace import check as old_check


def change(rows, match, mutate):
    mutate(next(r for r in rows if match(r)))


def remove(rows, match):
    rows.remove(next(r for r in rows if match(r)))


def is_history(r):
    return r.get("management") == {"op": "history", "position": 0, "key": 0}


def snapshot_claim(r, claim):
    return r.get("management") == {"op": "snapshot"} and r["result"]["claim"] == claim


def controls(cases):
    # Explicitly locate the receive paired with the oversized raw packet.
    def oversized(rs):
        i = next(i for i, r in enumerate(rs) if r.get("send") == 0 and isinstance(r["request"], str) and len(r["request"].encode()) == 513)
        rs[i + 1]["result"] = reply("accepted", value=2)
    checks = [
        ("accepted_unread", "lost-preselection-witness", lambda rs: remove(rs, lambda r: is_history(r) and r["result"]["status"] == "retained")),
        ("accepted_unread", "reject-committed-unread-reply", lambda rs: change(rs, lambda r: r.get("receive") == 0, lambda r: r.update(result=reply("denied")))),
        ("parked_fresh", "accept-old-parked-offer", lambda rs: change(rs, lambda r: r.get("receive") == 0, lambda r: r.update(result=reply("accepted", value=1)))),
        ("parked_fresh", "remove-parked-absence", lambda rs: remove(rs, is_history)),
        ("parked_fresh", "erase-hold-fact", lambda rs: change(rs, lambda r: r.get("hold") == 0, lambda r: r.update(hold=None))),
        ("direct_jump", "admit-skipped-route", lambda rs: change(rs, lambda r: r.get("receive") == 1, lambda r: r.update(result=reply("accepted", value=1)))),
        ("settlement_frame", "auto-settle", lambda rs: change(rs, lambda r: snapshot_claim(r, [0, 0, 0]) and r["result"]["positions"][0][1] == 1, lambda r: r["result"]["claim"].__setitem__(2, 1))),
        ("settlement_frame", "drop-settlement", lambda rs: change(rs, lambda r: snapshot_claim(r, [0, 0, 1]) and r["result"]["positions"][0][1] == 2, lambda r: r["result"]["claim"].__setitem__(2, 0))),
        ("wire_boundary", "accept-bool-position", lambda rs: change(rs, lambda r: r.get("management", {}).get("position") is False, lambda r: r.update(result=reply("selected")))),
        ("wire_boundary", "accept-513-byte-packet", oversized),
        ("handover", "unrelated-route-reset", lambda rs: change(rs, lambda r: r.get("management") == {"op": "snapshot"}, lambda r: r["result"]["positions"][1].__setitem__(1, 2))),
        ("handover", "rewrite-retained", lambda rs: change(rs, lambda r: r.get("receive") == 0 and r["result"]["status"] == "retained", lambda r: r["result"].update(value=999))),
        ("crash_at_commit", "missing-fault", lambda rs: remove(rs, lambda r: r.get("fault") == "before")),
        ("crash_at_commit", "missing-startup-cause", lambda rs: change(rs, lambda r: "missing_state" in r, lambda r: r.update(stderr="unknown"))),
        ("lost_selection", "omit-selection-fault", lambda rs: remove(rs, lambda r: r.get("fault") == "after")),
        ("accepted_unread", "omit-fresh-x-denial", lambda rs: remove(rs, lambda r: r.get("send") == 0 and r.get("request", {}).get("key") == 2)),
        ("accepted_unread", "omit-final-snapshot", lambda rs: rs.pop()),
        ("accepted_unread", "bool-route-label", lambda rs: change(rs, lambda r: r.get("send") == 1, lambda r: r.update(send=True))),
        ("parked_fresh", "omit-parked-peek", lambda rs: remove(rs, lambda r: "peek_unread" in r)),
        ("direct_jump", "omit-direct-jump-snapshots", lambda rs: remove(rs, lambda r: r.get("management") == {"op": "snapshot"})),
    ]
    rejected = []
    for case, name, mutant in checks:
        rows = deepcopy(cases[case])
        mutant(rows)
        try:
            validate_case(case, rows)
        except AssertionError:
            rejected.append(name)
        else:
            raise AssertionError(f"mutant survived: {name}")
    # Without the early witness, an ordinary history may still have a legal
    # explanation. The stronger case-coverage gate must reject it anyway.
    rows = deepcopy(cases["accepted_unread"])
    remove(rows, lambda r: is_history(r) and r["result"]["status"] == "retained")
    replay(rows)
    # Actual native trace is a red control for the historical checker, not
    # just for a synthetic mutant. Strip the history observations to expose
    # the original receive-order assumption directly.
    for trace in (cases["accepted_unread"], [r for r in cases["accepted_unread"]
                                          if r.get("management", {}).get("op") != "history"]):
        try:
            old_check(trace)
        except AssertionError:
            pass
        else:
            raise AssertionError("old checker accepted the delayed reply counterexample")
    return rejected


if __name__ == "__main__":
    cases = {}
    for path in sys.argv[1:]:
        cases.update(read_cases(path))
    print(json.dumps({"mutants_rejected": controls(cases)}, sort_keys=True))
