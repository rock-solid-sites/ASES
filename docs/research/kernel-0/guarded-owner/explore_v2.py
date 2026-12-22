"""Bounded guarded-owner exploration and distinguishing controls."""

from collections import deque
from dataclasses import dataclass, replace
import json


# route, key, kind: origins 0..2 at P and 3 at Q; 0 increment, 1 claim
OFFERS = tuple((route, key, kind) for route in range(4)
               for key in range(2) for kind in range(2))
MAX_DEPTH = 7
MAX_STATES = 200_000


def position(route):
    return int(route == 3)


@dataclass(frozen=True)
class State:
    routes: tuple = (0, 3)
    values: tuple = (0, 0)
    history: tuple = (None,) * 4
    claim: tuple | None = None
    settled: bool = False
    available: bool = True
    buffered: tuple | None = None


def swap(values, index, value):
    return values[:index] + (value,) + values[index + 1:]


def offer(state, message, *, mutant=None, cut="normal"):
    route, key, kind = message
    p = position(route)
    slot = p * 2 + key
    old = state.history[slot]
    if not state.available:
        return state, "unavailable"
    if old is not None:
        if old[:2] == (route, kind):
            if mutant == "overwrite-replay":
                return replace(state, history=swap(state.history, slot, (*old[:2], old[2] + 1))), "retained"
            return state, "retained"
        return state, "conflict"
    if mutant == "always-deny":
        return state, "denied"
    if route != state.routes[p] and mutant != "stale-buffer":
        return state, "denied"
    if kind == 1 and state.claim is not None:
        return state, "denied"
    if cut == "before":
        return state, "unknown"
    amount = state.values[p] + 1 if kind == 0 else 0
    values = swap(state.values, p, amount) if kind == 0 else state.values
    claim = (p, key) if kind == 1 else state.claim
    committed = replace(state, values=values, claim=claim,
                        history=swap(state.history, slot, (route, kind, amount)))
    return committed, "unknown" if cut == "after" else "accepted"


def handover(state, target=None, mutant=None):
    new_route = state.routes[0] + 1 if target is None else target
    if not state.available or not state.routes[0] < new_route <= 2:
        return state
    after = replace(state, routes=(new_route, -1 if mutant == "global-reset" else state.routes[1]))
    if mutant == "auto-settle":
        return replace(after, settled=True)
    if mutant == "drop-settlement":
        return replace(after, settled=False)
    return after


def successors(state):
    for message in OFFERS:
        for cut in ("normal", "before", "after"):
            after, reply = offer(state, message, cut=cut)
            yield ("offer", message, cut), after, reply
        if state.buffered is None:
            yield ("buffer", message), replace(state, buffered=message), None
    if state.buffered is not None:
        after, reply = offer(state, state.buffered)
        if reply != "unavailable":
            after = replace(after, buffered=None)
        yield ("deliver", state.buffered), after, reply
    for target in range(3):
        yield ("select", target), handover(state, target), None
    yield ("lose-current",), replace(state, available=False), None
    yield ("recover-exact",), replace(state, available=True), None
    if state.available and state.claim is not None:
        yield ("settle",), replace(state, settled=True), None


def invariant(before, event, after, reply):
    for old, new in zip(before.history, after.history):
        assert old is None or old == new, "retained binding rewritten"
    assert before.routes[1] == after.routes[1] == 3, "unrelated route changed"
    assert before.claim is None or before.claim == after.claim, "shared capacity reused"
    if after.claim is not None:
        p, key = after.claim
        assert after.history[p * 2 + key][1:] == (1, 0), "claim lost its accepted binding"
    assert not after.settled or after.claim is not None
    assert before.values[0] <= after.values[0] and before.values[1] <= after.values[1]
    if event[0] in ("offer", "deliver"):
        route, key, kind = event[1]
        p = position(route)
        old = before.history[p * 2 + key]
        assert before.routes == after.routes
        if reply in ("retained", "conflict", "unavailable", "denied"):
            assert replace(after, buffered=before.buffered) == before, "nonmutating reply changed owner"
        if reply == "unavailable":
            assert not before.available
        if reply == "retained":
            assert old is not None and old[:2] == (route, kind)
        if after.history != before.history:
            assert before.available and before.routes[p] == route, "effect used stale authority"
            assert old is None, "duplicate effect"
            assert kind == 0 or before.claim is None
        if reply == "accepted":
            assert after.history != before.history
    if event[0] == "select":
        target = event[1]
        expected = (replace(before, routes=(target, before.routes[1]))
                    if before.available and before.routes[0] < target <= 2 else before)
        assert after == expected, "selection changed non-route state or selected wrong route"
    if event[0] in ("lose-current", "recover-exact"):
        assert replace(after, available=before.available) == before, "recovery altered cut"


def explore():
    initial = State()
    todo = deque([(initial, 0)])
    seen = {initial}
    edges = 0
    for_depth = [1] + [0] * MAX_DEPTH
    while todo:
        before, depth = todo.popleft()
        if depth == MAX_DEPTH:
            continue
        for event, after, reply in successors(before):
            invariant(before, event, after, reply)
            edges += 1
            if after in seen:
                continue
            seen.add(after)
            assert len(seen) <= MAX_STATES, "state budget exhausted"
            for_depth[depth + 1] += 1
            todo.append((after, depth + 1))
    return {"states": len(seen), "edges": edges,
            "new_by_depth": for_depth, "max_depth": MAX_DEPTH}


def controls():
    initial = State()
    x, y, q = (0, 0, 0), (1, 1, 0), (3, 1, 0)
    first, reply = offer(initial, x)
    assert reply == "accepted"
    after = handover(first)
    assert offer(after, x) == (after, "retained")
    assert offer(after, y)[1] == offer(after, q)[1] == "accepted"
    second = handover(handover(initial))
    assert offer(second, x) == (second, "denied")
    assert offer(second, (2, 0, 0))[1] == "accepted"
    assert offer(initial, x, cut="before") == (initial, "unknown")
    landed, reply = offer(initial, x, cut="after")
    assert landed == first and reply == "unknown"
    assert offer(landed, x) == (landed, "retained")
    assert offer(replace(after, available=False), y)[1] == "unavailable"
    claimed, reply = offer(initial, (0, 0, 1))
    assert reply == "accepted"
    assert offer(claimed, (3, 0, 1)) == (claimed, "denied")
    assert replace(handover(claimed), settled=True).claim == claimed.claim
    jumped = handover(initial, 2)
    assert jumped == second
    assert offer(jumped, y) == (jumped, "denied")
    assert offer(jumped, (2, 0, 0))[1] == "accepted"
    settled = replace(claimed, settled=True)
    assert handover(claimed, 2).settled is False
    assert handover(settled, 2).settled is True
    failures = {}
    for name, before, event, (changed, response) in (
        ("stale-buffer", second, ("deliver", x), offer(second, x, mutant="stale-buffer")),
        ("overwrite-replay", after, ("offer", x), offer(after, x, mutant="overwrite-replay")),
        ("global-reset", first, ("select", 1), (handover(first, 1, mutant="global-reset"), None)),
        ("auto-settle", claimed, ("select", 2), (handover(claimed, 2, mutant="auto-settle"), None)),
        ("drop-settlement", settled, ("select", 2), (handover(settled, 2, mutant="drop-settlement"), None)),
        ("wrong-intermediate-route", initial, ("select", 2), (handover(initial, 1), None)),
        ("stale-recovery", second, ("recover-exact",), (replace(second, routes=(0, 3)), None)),
    ):
        try:
            invariant(before, event, changed, response)
        except AssertionError as failure:
            failures[name] = str(failure)
        else:
            raise AssertionError(f"mutant survived: {name}")
    assert offer(initial, x, mutant="always-deny")[1] == "denied"
    failures["always-deny"] = "lawful current positive control lost"
    return failures


if __name__ == "__main__":
    print(json.dumps({"exploration": explore(), "mutants_rejected": controls()}, sort_keys=True))
