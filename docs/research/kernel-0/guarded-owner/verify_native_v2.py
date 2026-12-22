"""Additional native witnesses; original owner, worker and driver stay frozen."""
import json
from copy import deepcopy
import os
import socket
from pathlib import Path
import tempfile
import time

from verify_native import Fixture, expect
from check_trace_v2 import validate_case, reply


def history(f, key):
    request = {"op": "history", "position": 0, "key": key}
    f.manager.send(json.dumps(request).encode())
    result = json.loads(f.manager.recv(65536))
    f.trace.append({"management": request, "result": result})
    return result


def accepted_unread(f):
    f.start()
    f.send(0, {"op": "increment", "key": 0})
    # Poll the protected owner, not the worker reply. A completed positive
    # history read precedes invocation of selection. No timing assumption.
    deadline = time.monotonic() + 3
    while True:
        got = history(f, 0)
        if got == reply("retained", binding=[0, "increment", 1]):
            break
        expect(got, reply("absent"))
        assert time.monotonic() < deadline, "owner commit not witnessed"
        time.sleep(0.005)
    f.manage("select", "selected", position=0, expected=0, next=1)
    expect(history(f, 0), reply("retained", binding=[0, "increment", 1]))
    f.receive(0, "accepted", value=1)
    f.offer(0, "increment", 2, "denied")
    f.offer(1, "increment", 1, "accepted", value=2)
    f.offer(3, "increment", 0, "accepted", value=1)
    expect(f.snapshot()["positions"], [[0, 1, 2], [1, 3, 1]])


def parked_fresh(f):
    f.start(hold=0)
    f.send(0, {"op": "increment", "key": 0})
    f.manage("select", "selected", position=0, expected=0, next=1)
    expect(history(f, 0), reply("absent"))
    # Independently witness via non-consuming socket peek that X's datagram is
    # still sitting unread in the owner-side kernel queue before stopping.
    peeked = f.ends[1].recv(65536, socket.MSG_PEEK | socket.MSG_DONTWAIT)
    f.trace.append({"peek_unread": 0, "bytes": len(peeked), "request": json.loads(peeked.decode())})
    f.stop()
    f.start()
    f.receive(0, "denied")
    expect(history(f, 0), reply("absent"))
    f.offer(1, "increment", 1, "accepted", value=1)
    f.offer(3, "increment", 0, "accepted", value=1)
    expect(f.snapshot()["positions"], [[0, 1, 1], [1, 3, 1]])


def direct_jump(f):
    f.start()
    f.offer(0, "claim", 0, "accepted", value=0)
    before = deepcopy(f.snapshot())
    f.manage("select", "selected", position=0, expected=0, next=2)
    before["positions"][0][1] = 2
    expect(f.snapshot(), before)
    f.offer(0, "increment", 1, "denied")
    f.offer(1, "increment", 1, "denied")
    f.offer(2, "increment", 1, "accepted", value=1)
    f.offer(3, "increment", 0, "accepted", value=1)
    expect(f.snapshot()["positions"], [[0, 2, 1], [1, 3, 1]])


def settlement_frame(f):
    f.start()
    f.offer(0, "claim", 0, "accepted", value=0)
    before = deepcopy(f.snapshot())
    f.manage("select", "selected", position=0, expected=0, next=1)
    before["positions"][0][1] = 1
    expect(f.snapshot(), before)
    f.manage("settle", "settled", position=0, key=0)
    before["claim"][2] = 1
    expect(f.snapshot(), before)
    f.manage("select", "selected", position=0, expected=1, next=2)
    before["positions"][0][1] = 2
    expect(f.snapshot(), before)
    f.offer(2, "increment", 1, "accepted", value=1)
    expect(f.snapshot()["positions"], [[0, 2, 1], [1, 3, 0]])


def wire_boundary(f):
    f.start()
    f.manage("select", "bad-request", position=False, expected=0, next=1)
    f.manage("select", "denied", position=0, expected=False, next=1)
    f.manage("select", "bad-request", position=0, expected=0, next=1, extra=0)
    f.send(0, {"op": "increment", "key": False})
    f.receive(0, "bad-request")
    f.send(0, {"op": "increment", "key": 0, "extra": 0})
    f.receive(0, "bad-request")
    for k, length, status in ((0, 512, "accepted"), (1, 513, "bad-request")):
        raw = json.dumps({"op": "increment", "key": k})
        f.send(0, raw + " " * (length - len(raw)))
        f.receive(0, status, **({"value": 1} if status == "accepted" else {}))
    expect(history(f, 1), reply("absent"))
    f.offer(0, "increment", 1, "accepted", value=2)
    expect(f.snapshot()["positions"], [[0, 0, 2], [1, 3, 0]])


if __name__ == "__main__":
    os.umask(0o077)
    for matrix in (accepted_unread, parked_fresh, direct_jump, settlement_frame, wire_boundary):
        with tempfile.TemporaryDirectory(prefix="kernel0-w6-repair-") as tmp:
            with Fixture(Path(tmp)) as f:
                try:
                    matrix(f)
                    validate_case(matrix.__name__, f.trace)
                finally:
                    print(json.dumps({"case": matrix.__name__, "trace": f.trace}), flush=True)
        print(json.dumps({"passed": matrix.__name__}), flush=True)
