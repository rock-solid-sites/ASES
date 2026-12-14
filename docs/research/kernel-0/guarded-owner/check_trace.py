"""Check retained native traces against an independent guarded reference."""

from copy import deepcopy
import json
from pathlib import Path
import sys


def reply(status, **fields):
    return {"status": status, **fields}


class Reference:
    def __init__(self):
        self.current = [0, 3]
        self.results = {}
        self.obligation = None
        self.settled = False

    def apply(self, route, message):
        if not isinstance(message, dict) or set(message) != {"op", "key"}:
            return reply("bad-request")
        p = int(route == 3)
        slot, op = (p, message["key"]), message["op"]
        if op not in ("increment", "claim") or type(slot[1]) is not int or not 0 <= slot[1] < 10000:
            return reply("bad-request")
        previous = self.results.get(slot)
        if previous is not None:
            return reply("retained", value=previous[2]) if previous[:2] == (route, op) else reply("conflict")
        if route != self.current[p] or (op == "claim" and self.obligation is not None):
            return reply("denied")
        outcome = 0
        if op == "claim":
            self.obligation = slot
        else:
            outcome = self.value(p) + 1
        self.results[slot] = (route, op, outcome)
        return reply("accepted", value=outcome)

    def value(self, position):
        return sum(p == position and op == "increment"
                   for (p, _), (_, op, _) in self.results.items())

    def manage(self, message):
        op = message["op"]
        if op == "snapshot":
            return reply("observed", positions=[[p, route, self.value(p)]
                                               for p, route in enumerate(self.current)],
                         receipts=[[p, key, *result] for (p, key), result in sorted(self.results.items())],
                         claim=[*self.obligation, int(self.settled)] if self.obligation else None)
        p = message["position"]
        if op == "select":
            old, new = message["expected"], message["next"]
            if p != 0 or not 0 <= old < new <= 2:
                return reply("denied")
            if self.current[p] != old:
                return reply("conflict")
            self.current[p] = new
            return reply("selected")
        slot = (p, message["key"])
        if op == "history":
            item = self.results.get(slot)
            return reply("retained", binding=list(item)) if item else reply("absent")
        assert op == "settle"
        if self.obligation != slot:
            return reply("denied")
        if self.settled:
            return reply("retained")
        self.settled = True
        return reply("settled")


def check(records):
    state = Reference()
    workers, pending = {}, {}
    owner, expected_fault, held, management_pending = None, None, None, None
    replies = effects = 0
    for row in records:
        if "worker" in row:
            assert row["ready"] and row["database_open_denied"]
            assert row["worker"] not in workers and row["pid"] not in workers.values()
            assert len(row["descriptors"]) == 4 and row["descriptors"][:3] == [0, 1, 2]
            workers[row["worker"]] = row["pid"]
        elif "owner" in row:
            assert owner is None and row["owner"] not in workers.values()
            owner, held, expected_fault = row["owner"], row["hold"], row["fault"]
        elif "stopped" in row:
            assert row["stopped"] == owner and set(pending) <= {held}
            assert row["code"] == -9
            owner = None
        elif "send" in row:
            route = row["send"]
            assert owner is not None and route in workers and route not in pending
            pending[route] = row["request"]
        elif "receive" in row:
            route = row["receive"]
            assert owner is not None and route != held and route in pending
            expected = state.apply(route, pending.pop(route))
            assert row["result"] == expected, (row, expected)
            replies += 1
            effects += int(expected["status"] == "accepted")
        elif "management" in row:
            assert owner is not None and management_pending is None
            expected = state.manage(row["management"])
            assert row["result"] == expected, (row, expected)
            replies += 1
        elif "management-sent" in row:
            assert owner is not None and management_pending is None
            management_pending = row["management-sent"]
        elif "fault" in row:
            assert owner is not None and expected_fault is not None
            stage, route, key = row["fault"], row["route"], row["key"]
            assert expected_fault == [stage, "manager" if route is None else route, key]
            cut = state if stage == "after" else deepcopy(state)
            if route is None:
                assert management_pending["position"] == key
                assert cut.manage(management_pending)["status"] == "selected"
                management_pending = None
            else:
                request = pending.pop(route)
                assert request["key"] == key
                assert cut.apply(route, request)["status"] == "accepted"
                effects += int(stage == "after")
            expected_fault = None
        elif "executor_exited" in row:
            route = row["executor_exited"]
            assert route not in pending and workers.pop(route) == row["pid"]
        elif "missing_state" in row:
            assert row["missing_state"] == "startup-refused" and owner is not None
            owner = None
        else:
            raise AssertionError(f"unknown native trace event: {row}")
    assert not pending and management_pending is None
    assert effects == len(state.results)
    return {"replies": replies, "durable_worker_effects": effects}


def controls(cases):
    mutations = (
        ("handover", "restore-Q-incorrectly",
         lambda row: row.get("management", {}).get("op") == "snapshot",
         lambda row: row["result"]["positions"][1].__setitem__(1, 2)),
        ("handover", "overwrite-retained-result",
         lambda row: row.get("result", {}).get("status") == "retained" and row.get("receive") == 0,
         lambda row: row["result"].__setitem__("value", 999)),
        ("delayed_fresh", "accept-delayed-old-route",
         lambda row: row.get("receive") == 0,
         lambda row: row.__setitem__("result", reply("accepted", value=1))),
        ("crash_at_commit", "claim-effect-on-unpublished-cut",
         lambda row: row.get("fault") == "before",
         lambda row: row.__setitem__("fault", "after")),
        ("lost_selection", "restore-predecessor-selection",
         lambda row: row.get("management", {}).get("op") == "snapshot",
         lambda row: row["result"]["positions"][0].__setitem__(1, 0)),
    )
    rejected = []
    for case, name, matches, mutate in mutations:
        altered = deepcopy(cases[case])
        mutate(next(row for row in altered if matches(row)))
        try:
            check(altered)
        except AssertionError:
            rejected.append(name)
        else:
            raise AssertionError(f"modified native trace passed: {name}")
    return rejected


if __name__ == "__main__":
    rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
    cases = {row["case"]: row["trace"] for row in rows if "case" in row}
    markers = [row["passed"] for row in rows if "passed" in row]
    expected_cases = {"handover", "delayed_fresh", "crash_at_commit", "lost_selection"}
    assert set(cases) == set(markers) == expected_cases and len(rows) == 2 * len(expected_cases)
    print(json.dumps({"cases": {name: check(records) for name, records in cases.items()},
                      "mutants_rejected": controls(cases)}, sort_keys=True))
