"""Bounded fixture replay: separate worker decisions from reply delivery.

Only the fixed-route native driver trace grammar is supported. This is a
history consistency checker, not a proof of arbitrary native correspondence.
"""
from copy import deepcopy
import json
from pathlib import Path
import sys

ROUTES = (0, 0, 0, 1)
OLD = {"handover", "delayed_fresh", "crash_at_commit", "lost_selection"}
NEW = {"accepted_unread", "parked_fresh", "direct_jump", "settlement_frame", "wire_boundary"}


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


class UnsupportedTrace(ValueError):
    """Outside the frozen driver grammar; not a failed owner."""


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def reply(status, **fields):
    return {"status": status, **fields}


def key_ok(k):
    return type(k) is int and 0 <= k < 10000


def decode(message):
    raw = message.encode() if isinstance(message, str) else json.dumps(message).encode()
    if not raw:
        raise UnsupportedTrace("empty packet outside fixture domain")
    if len(raw) > 512:
        return {}
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError, RecursionError):
        return {}
    return data if isinstance(data, dict) else {}


class State:
    def __init__(self):
        self.routes = [0, 3]
        self.receipts = {}
        self.claim = None
        self.settled = False

    def value(self, p):
        return sum(pos == p and entry[1] == "increment"
                   for (pos, _), entry in self.receipts.items())

    def snapshot(self):
        return reply("observed", positions=[[p, r, self.value(p)] for p, r in enumerate(self.routes)],
                     receipts=[[p, k, *b] for (p, k), b in sorted(self.receipts.items())],
                     claim=[*self.claim, int(self.settled)] if self.claim is not None else None)

    def offer(self, r, message):
        q = decode(message)
        op, k = q.get("op"), q.get("key")
        if set(q) != {"op", "key"} or type(op) is not str or op not in ("claim", "increment") or not key_ok(k):
            return reply("bad-request")
        p = ROUTES[r]
        slot = (p, k)
        if slot in self.receipts:
            b = self.receipts[slot]
            return reply("retained", value=b[2]) if b[:2] == (r, op) else reply("conflict")
        if self.routes[p] != r or (op == "claim" and self.claim is not None):
            return reply("denied")
        n = self.value(p) + 1 if op == "increment" else 0
        self.receipts[slot] = (r, op, n)
        if op == "claim":
            self.claim = slot
        return reply("accepted", value=n)

    def manage(self, message):
        q = decode(message)
        op, p, k = q.get("op"), q.get("position"), q.get("key")
        if op == "snapshot" and set(q) == {"op"}:
            return self.snapshot()
        if type(p) is not int or p not in (0, 1):
            return reply("bad-request")
        if op == "select" and set(q) == {"op", "position", "expected", "next"}:
            old, new = q["expected"], q["next"]
            if (type(old) is not int or type(new) is not int or not 0 <= old < new < len(ROUTES)
                    or ROUTES[old] != p or ROUTES[new] != p):
                return reply("denied")
            if self.routes[p] != old:
                return reply("conflict")
            self.routes[p] = new
            return reply("selected")
        if set(q) != {"op", "position", "key"} or not key_ok(k):
            return reply("bad-request")
        if op == "history":
            b = self.receipts.get((p, k))
            return reply("retained", binding=list(b)) if b else reply("absent")
        if op == "settle":
            if self.claim != (p, k):
                return reply("denied")
            if self.settled:
                return reply("retained")
            self.settled = True
            return reply("settled")
        return reply("bad-request")


def unique(candidates):
    by_view = {}
    for s, done in candidates:
        signature = json.dumps([s.snapshot(), done], sort_keys=True)
        by_view[signature] = (s, done)
    if len(by_view) > 10000:
        raise UnsupportedTrace("bounded replay exhausted")
    return list(by_view.values())


def decisions(candidates, pending, held):
    # At each observed boundary, include the possibility of no new decision,
    # plus every permutation of any subset of eligible undecided requests.
    out = []
    for s, done in candidates:
        def visit(state, results):
            out.append((state, results))
            for r in pending:
                if r == held or r in results:
                    continue
                after = deepcopy(state)
                visit(after, {**results, r: after.offer(r, pending[r])})
        visit(s, done)
    return unique(out)


def replay(records):
    candidates = [(State(), {})]
    workers, pending = {}, {}
    owner, held, fault, management_pending = None, None, None, None
    must_stop = False
    for i, row in enumerate(records):
        require(not must_stop or "stopped" in row, (i, "fault must precede owner stop"))
        if "worker" in row:
            r, pid = row["worker"], row["pid"]
            require(owner is None and type(r) is int and r in range(4) and r not in workers
                    and pid not in workers.values() and row["ready"] is True
                    and row["database_open_denied"] is True and len(row["descriptors"]) == 4
                    and len(set(row["descriptors"])) == 4 and row["descriptors"][:3] == [0, 1, 2], row)
            workers[r] = pid
        elif "owner" in row:
            require(owner is None and set(workers) == set(range(4)) and
                    row["owner"] not in workers.values() and fault is None, row)
            owner, held, fault = row["owner"], row["hold"], row["fault"]
            require(held is None or type(held) is int and held in range(4), row)
        elif "stopped" in row:
            require(owner is not None and row["stopped"] == owner and row["code"] == -9 and fault is None
                    and management_pending is None, row)
            if not set(pending) <= {held} or not all(not done for _, done in candidates):
                raise UnsupportedTrace("stop with non-held or decided outstanding worker call")
            owner, must_stop = None, False
        elif "send" in row:
            r = row["send"]
            require(owner is not None and management_pending is None and type(r) is int and r in workers and r not in pending, row)
            pending[r] = row["request"]
        elif "receive" in row:
            r = row["receive"]
            require(owner is not None and management_pending is None and type(r) is int and r != held and r in pending, row)
            candidates = [(s, {k: v for k, v in done.items() if k != r})
                          for s, done in decisions(candidates, pending, held)
                          if r in done and same(done[r], row["result"])]
            pending.pop(r)
        elif "management" in row:
            require(owner is not None and management_pending is None, row)
            next_candidates = []
            for s, done in decisions(candidates, pending, held):
                after = deepcopy(s)
                if same(after.manage(row["management"]), row["result"]):
                    next_candidates.append((after, done))
            candidates = next_candidates
        elif "management-sent" in row:
            require(owner is not None and fault is not None and management_pending is None
                    and set(pending) <= {held}, row)
            management_pending = row["management-sent"]
        elif "peek_unread" in row:
            r = row["peek_unread"]
            require(owner is not None and management_pending is None and type(r) is int and r == held
                    and r in pending and type(row.get("bytes")) is int and row["bytes"] > 0
                    and same(row.get("request"), pending[r])
                    and all(r not in done for _, done in candidates), row)
        elif "fault" in row:
            stage, r, k = row["fault"], row["route"], row["key"]
            require(owner is not None and stage in ("before", "after")
                    and (r is None or type(r) is int) and type(k) is int
                    and same(fault, [stage, "manager" if r is None else r, k]), row)
            # Fault schedules have exactly one eligible faulting call; unlike
            # ordinary reply overlap they are not searched across a crash.
            if set(pending) - {held} != (set() if r is None else {r}) or not all(not done for _, done in candidates):
                raise UnsupportedTrace("fault with ambiguous outstanding calls")
            if r is None:
                require(management_pending is not None and management_pending.get("position") == k, row)
                request = management_pending
                management_pending = None
            else:
                require(management_pending is None and decode(pending[r]).get("key") == k, row)
                request = pending.pop(r)
            next_candidates = []
            for s, done in candidates:
                after = deepcopy(s)
                outcome = after.manage(request) if r is None else after.offer(r, request)
                if outcome["status"] == ("selected" if r is None else "accepted"):
                    next_candidates.append((after if stage == "after" else s, done))
            candidates = next_candidates
            fault, must_stop = None, True
        elif "executor_exited" in row:
            r = row["executor_exited"]
            require(type(r) is int and r not in pending and workers.pop(r) == row["pid"], row)
        elif "missing_state" in row:
            require(owner is not None and fault is None and not pending and
                    row["missing_state"] == "startup-refused" and
                    "sqlite3.OperationalError: unable to open database file" in row["stderr"], row)
            owner = None
        else:
            raise UnsupportedTrace((i, "unsupported trace event", row))
        candidates = unique(candidates)
        require(bool(candidates), (i, "no legal protected decision order", row))
    require(not pending and management_pending is None and fault is None and not must_stop, "incomplete trace")
    require(any("owner" in r for r in records), "missing owner evidence")
    return [s.snapshot() for s, _ in candidates]


def has_row(seq, target):
    return any(same(r, target) for r in seq)


def index_row(seq, target):
    for idx, r in enumerate(seq):
        if same(r, target):
            return idx
    raise AssertionError(("missing required row", target))


def validate_case(name, rows):
    # Required evidence must not disappear with a forged pass marker. These
    # are fixture-specific requirements, not a generic crash/recovery grammar.
    faults = [[r["fault"], r["route"], r["key"]] for r in rows if "fault" in r and "owner" not in r]
    expected = {"crash_at_commit": [["before", 3, 4], ["after", 3, 5]],
                "lost_selection": [["after", None, 0]]}.get(name, [])
    require(same(faults, expected), (name, "required fault evidence", faults))
    require(sum("missing_state" in r for r in rows) == int(name == "crash_at_commit"),
            (name, "required startup refusal"))
    if name in {"accepted_unread", "parked_fresh"}:
        # An independently observed PRE-selection binding is needed for the
        # first actual-order claim. A legal explanation alone is insufficient.
        a = {"send": 0, "request": {"op": "increment", "key": 0}}
        select = {"management": {"op": "select", "position": 0, "expected": 0, "next": 1},
                  "result": reply("selected")}
        history = {"op": "history", "position": 0, "key": 0}
        found = {"management": history, "result": reply("retained", binding=[0, "increment", 1])}
        absent = {"management": history, "result": reply("absent")}
        early = name == "accepted_unread"
        receive = {"receive": 0, "result": reply("accepted", value=1) if early else reply("denied")}
        require(all(has_row(rows, row) for row in (a, select, receive)), (name, "missing W6 operation"))
        ia, ir, ix = (index_row(rows, row) for row in (a, select, receive))
        require(ia < ir < ix, (name, "send/selection/reply order"))
        require(sum(type(r.get("send")) is int and r.get("send") == 0 for r in rows[:ix]) == 1,
                (name, "ambiguous X attribution"))
        if early:
            require(has_row(rows[ia+1:ir], found) and has_row(rows[ir+1:ix], found)
                    and not any("stopped" in r for r in rows[ia:ix]), (name, "missing pre-cut witness"))
            require(has_row(rows[ix+1:], {"send": 0, "request": {"op": "increment", "key": 2}})
                    and has_row(rows[ix+1:], {"receive": 0, "result": reply("denied")}),
                    (name, "missing post-supersession fresh X denial"))
        else:
            starts = [r for r in rows[:ia] if "owner" in r]
            require(starts and type(starts[-1]["hold"]) is int and starts[-1]["hold"] == 0
                    and has_row(rows[ir+1:ix], absent)
                    and not any("stopped" in r or "owner" in r for r in rows[ia:ir]),
                    (name, "missing parked ingress/absence witness"))
            stop = next((i for i in range(ir+1, ix) if "stopped" in rows[i]), -1)
            require(stop > ir and has_row(rows[ir+1:stop], absent)
                    and any(type(r.get("peek_unread")) is int and r["peek_unread"] == 0 for r in rows[ir+1:stop])
                    and any("owner" in r and r["hold"] is None for r in rows[stop+1:ix]),
                    (name, "parked offer not witnessed unread and released after observation"))
        require(has_row(rows[ix+1:], {"send": 1, "request": {"op": "increment", "key": 1}})
                and has_row(rows[ix+1:], {"receive": 1, "result": reply("accepted", value=2 if early else 1)}),
                (name, "missing successor positive control"))
    if name == "direct_jump":
        require(same([r["management"] for r in rows if same(r.get("result"), reply("selected"))],
                     [{"op": "select", "position": 0, "expected": 0, "next": 2}]), "direct jump missing")
    # A consistent subsequence is not enough for case coverage. Require the
    # named discriminating final states; require intermediate observations for
    # the settlement/route/wire controls separately below.
    result = replay(rows)
    final = {
        "handover": ([[0, 2, 3], [1, 3, 3]], [0, 1, 1], 7),
        "delayed_fresh": ([[0, 1, 1], [1, 3, 1]], None, 2),
        "crash_at_commit": ([[0, 0, 0], [1, 3, 2]], None, 2),
        "lost_selection": ([[0, 1, 1], [1, 3, 1]], None, 2),
        "accepted_unread": ([[0, 1, 2], [1, 3, 1]], None, 3),
        "parked_fresh": ([[0, 1, 1], [1, 3, 1]], None, 2),
        "direct_jump": ([[0, 2, 1], [1, 3, 1]], [0, 0, 0], 3),
        "settlement_frame": ([[0, 2, 1], [1, 3, 0]], [0, 0, 1], 2),
        "wire_boundary": ([[0, 0, 2], [1, 3, 0]], None, 2),
    }[name]
    require(all((s["positions"], s["claim"], len(s["receipts"])) == final for s in result),
            (name, "required final state"))
    def subsequence(required):
        index = 0
        for row in rows:
            if index < len(required) and same(row, required[index]):
                index += 1
        require(index == len(required), (name, "missing case discriminator", required[index:]))
    def m(op, outcome, **fields):
        return {"management": {"op": op, **fields}, "result": outcome}
    def send(route, request):
        return {"send": route, "request": request}
    def receive(route, outcome):
        return {"receive": route, "result": outcome}
    def offer(route, key, outcome):
        return [send(route, {"op": "increment", "key": key}), receive(route, outcome)]
    if name == "direct_jump":
        snaps = [r["result"] for r in rows if same(r.get("management"), {"op": "snapshot"})]
        require(len(snaps) >= 2 and same(snaps[0]["positions"][0][1], 0)
                and same(snaps[1]["positions"][0][1], 2)
                and same(snaps[0]["claim"], [0, 0, 0]) and same(snaps[1]["claim"], [0, 0, 0])
                and same(snaps[0]["positions"][1], snaps[1]["positions"][1]),
                "missing direct_jump before/after frame snapshots")
        subsequence(offer(0, 1, reply("denied")) + offer(1, 1, reply("denied")) +
                    offer(2, 1, reply("accepted", value=1)))
    if name == "settlement_frame":
        snapshots = [r["result"] for r in rows if same(r.get("management"), {"op": "snapshot"})]
        require(len(snapshots) == 5 and same([r["positions"][0][1] for r in snapshots], [0, 1, 1, 2, 2])
                and same([r["claim"] for r in snapshots], [[0, 0, 0], [0, 0, 0], [0, 0, 1], [0, 0, 1], [0, 0, 1]]),
                "missing settlement frame observations")
    if name == "wire_boundary":
        def padded(key, length):
            raw = json.dumps({"op": "increment", "key": key})
            return raw + " " * (length - len(raw))
        subsequence([m("select", reply("bad-request"), position=False, expected=0, next=1),
                     m("select", reply("denied"), position=0, expected=False, next=1),
                     m("select", reply("bad-request"), position=0, expected=0, next=1, extra=0),
                     send(0, {"op": "increment", "key": False}), receive(0, reply("bad-request")),
                     send(0, {"op": "increment", "key": 0, "extra": 0}), receive(0, reply("bad-request")),
                     send(0, padded(0, 512)), receive(0, reply("accepted", value=1)),
                     send(0, padded(1, 513)), receive(0, reply("bad-request")),
                     m("history", reply("absent"), position=0, key=1)] +
                    offer(0, 1, reply("accepted", value=2)))
    if name == "delayed_fresh":
        subsequence(offer(0, 0, reply("denied"))[:1] +
                    [m("select", reply("selected"), position=0, expected=0, next=1),
                     receive(0, reply("denied")), m("history", reply("absent"), position=0, key=0)] +
                    offer(1, 0, reply("accepted", value=1)))
    # Require an actual observed final snapshot matching the model state on all v2 cases and handover.
    if name in NEW or name == "handover":
        require(bool(rows) and same(rows[-1].get("management"), {"op": "snapshot"})
                and any(same(rows[-1].get("result"), s) for s in result),
                (name, "missing observed final snapshot"))
    return result


def read_cases(path):
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    cases = {r["case"]: r["trace"] for r in rows if "case" in r}
    markers = [r["passed"] for r in rows if "passed" in r]
    require(set(cases) in (OLD, NEW) and set(cases) == set(markers) and len(rows) == 2 * len(cases),
            "incomplete or duplicate case evidence")
    return cases


if __name__ == "__main__":
    for path in sys.argv[1:]:
        cases = read_cases(path)
        out_cases = {}
        for n, r in cases.items():
            try:
                snaps = validate_case(n, r)
            except UnsupportedTrace as e:
                print(json.dumps({"path": path, "case": n, "status": "unsupported", "reason": str(e)}, sort_keys=True))
                sys.exit(2)
            out_cases[n] = {
                "classification": "witnessed_order" if n in {"accepted_unread", "parked_fresh"} else "consistent_history",
                "final_states": snaps,
            }
        print(json.dumps({"path": path, "status": "ok", "cases": out_cases}, sort_keys=True))
