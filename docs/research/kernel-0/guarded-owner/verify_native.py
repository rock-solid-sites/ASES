"""Drive real owner and worker subprocesses through the guarded local cut."""

import json
import os
from pathlib import Path
import select
import signal
import socket
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ENV = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C"}


def read_line(process):
    assert select.select([process.stdout], [], [], 5)[0], "child response timed out"
    line = process.stdout.readline()
    if not line:
        raise AssertionError(f"child stopped: {process.stderr.read().decode()}")
    return json.loads(line)


def expect(actual, expected):
    assert actual == expected, (actual, expected)


class Fixture:
    def __init__(self, root):
        self.db = root / "owner.db"
        self.trace = []
        self.owner = None
        self.workers = []
        self.ends = []

    def __enter__(self):
        try:
            subprocess.run([sys.executable, "-I", "-B", HERE / "owner.py", "init", self.db],
                           cwd=self.db.parent, env=ENV, check=True, timeout=5)
            self.manager, owner = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            self.manager.settimeout(5)
            self.ends.append(owner)
            for route in range(4):
                client, owner = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
                self.ends.append(owner)
                with client:
                    worker = subprocess.Popen(
                        [sys.executable, "-I", "-B", HERE / "worker.py", str(client.fileno()), self.db],
                        cwd=self.db.parent, env=ENV, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, pass_fds=(client.fileno(),))
                self.workers.append(worker)
                ready = read_line(worker)
                assert ready["ready"] and ready["database_open_denied"]
                expect(ready["pid"], worker.pid)
                self.trace.append({"worker": route, **ready})
            return self
        except BaseException:
            self.__exit__(*sys.exc_info())
            raise

    def __exit__(self, *unused):
        if self.owner is not None:
            self.stop()
        for worker in self.workers:
            if worker.poll() is None:
                worker.kill()
            worker.communicate(timeout=5)
        for channel in self.ends:
            channel.close()
        if hasattr(self, "manager"):
            self.manager.close()

    def start(self, *, hold=None, fault=None, path=None):
        assert self.owner is None
        fds = tuple(channel.fileno() for channel in self.ends)
        argv = [sys.executable, "-I", "-B", HERE / "owner.py", "serve",
                path or self.db, *map(str, fds)]
        if hold is not None:
            argv.extend(("--hold", str(hold)))
        if fault is not None:
            argv.extend(("--fault", *map(str, fault)))
        self.owner = subprocess.Popen(argv, cwd=self.db.parent, env=ENV, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, pass_fds=fds)
        self.trace.append({"owner": self.owner.pid, "hold": hold, "fault": fault})
        if path is not None:
            stdout, stderr = self.owner.communicate(timeout=5)
            assert self.owner.returncode != 0 and not stdout and not path.exists()
            assert b"unable to open database file" in stderr
            self.trace.append({"missing_state": "startup-refused", "stderr": stderr.decode()})
            self.owner = None
            return
        expect(read_line(self.owner), {"ready": True})

    def stop(self):
        self.owner.kill()
        stdout, stderr = self.owner.communicate(timeout=5)
        assert self.owner.returncode == -signal.SIGKILL, (stdout, stderr, self.owner.returncode)
        self.trace.append({"stopped": self.owner.pid, "code": self.owner.returncode})
        self.owner = None

    def command(self, route, request):
        worker = self.workers[route]
        worker.stdin.write(json.dumps(request).encode() + b"\n")
        worker.stdin.flush()
        return read_line(worker)

    def send(self, route, request):
        expect(self.command(route, {"send": request}), {"sent": True})
        self.trace.append({"send": route, "request": request})

    def receive(self, route, expected, **fields):
        result = self.command(route, {"receive": True})
        self.trace.append({"receive": route, "result": result})
        expect(result, {"status": expected, **fields})

    def offer(self, route, op, key, status, **fields):
        self.send(route, {"op": op, "key": key})
        self.receive(route, status, **fields)

    def manage(self, op, status, **args):
        request = {"op": op, **args}
        self.manager.send(json.dumps(request).encode())
        actual = json.loads(self.manager.recv(65536))
        self.trace.append({"management": request, "result": actual})
        expect(actual["status"], status)
        return actual

    def reached(self, stage, route, key):
        fault = {"fault": stage, "route": route, "key": key}
        expect(read_line(self.owner), fault)
        self.trace.append(fault)

    def snapshot(self):
        return self.manage("snapshot", "observed")


def handover(fixture):
    fixture.start()
    fixture.offer(0, "increment", 0, "accepted", value=1)
    fixture.offer(0, "claim", 1, "accepted", value=0)
    fixture.offer(3, "claim", 1, "denied")
    fixture.offer(3, "increment", 0, "accepted", value=1)
    fixture.stop()

    fixture.start(hold=0)
    fixture.send(0, {"op": "increment", "key": 2})
    fixture.manage("select", "selected", position=0, expected=0, next=1)
    fixture.manage("select", "conflict", position=0, expected=0, next=2)
    fixture.offer(1, "increment", 2, "accepted", value=2)
    fixture.offer(3, "increment", 1, "accepted", value=2)
    fixture.manage("select", "selected", position=0, expected=1, next=2)
    fixture.stop()

    fixture.start()
    # A real queued X offer used the same key Y accepted. Its binding conflicts.
    # Distinct stale-key denial below addresses freshness separately.
    fixture.receive(0, "conflict")
    before = fixture.snapshot()
    fixture.offer(0, "increment", 3, "denied")
    fixture.offer(1, "increment", 3, "denied")
    fixture.offer(0, "increment", 0, "retained", value=1)
    fixture.offer(0, "claim", 0, "conflict")
    fixture.offer(2, "increment", 0, "conflict")
    fixture.send(0, {"op": "select", "position": 0, "expected": 2, "next": 0})
    fixture.receive(0, "bad-request")
    fixture.send(0, {"op": "increment", "key": 3, "route": 2})
    fixture.receive(0, "bad-request")
    fixture.send(0, " " * 600 + '{"op":"increment","key":3}')
    fixture.receive(0, "bad-request")
    expect(fixture.snapshot(), before)
    fixture.offer(2, "increment", 3, "accepted", value=3)
    fixture.offer(3, "increment", 2, "accepted", value=3)
    fixture.manage("history", "retained", position=0, key=0)
    x = fixture.workers[0]
    x.stdin.write(b"{}\n")
    x.stdin.flush()
    x.communicate(timeout=5)
    expect(x.returncode, 0)
    fixture.trace.append({"executor_exited": 0, "pid": x.pid})
    fixture.manage("settle", "settled", position=0, key=1)
    fixture.manage("settle", "retained", position=0, key=1)
    after = fixture.snapshot()
    expect(after["positions"], [[0, 2, 3], [1, 3, 3]])
    expect(after["claim"], [0, 1, 1])
    expect(len(after["receipts"]), 7)


def delayed_fresh(fixture):
    fixture.start(hold=0)
    fixture.send(0, {"op": "increment", "key": 0})
    fixture.manage("select", "selected", position=0, expected=0, next=1)
    fixture.stop()
    fixture.start()
    fixture.receive(0, "denied")
    fixture.manage("history", "absent", position=0, key=0)
    fixture.offer(1, "increment", 0, "accepted", value=1)
    fixture.offer(3, "increment", 0, "accepted", value=1)


def crash_at_commit(fixture):
    fixture.start(fault=("before", 3, 4))
    fixture.send(3, {"op": "increment", "key": 4})
    fixture.reached("before", 3, 4)
    fixture.stop()
    fixture.start(fault=("after", 3, 5))
    fixture.manage("history", "absent", position=1, key=4)
    fixture.offer(3, "increment", 4, "accepted", value=1)
    fixture.send(3, {"op": "increment", "key": 5})
    fixture.reached("after", 3, 5)
    fixture.stop()
    fixture.start()
    fixture.offer(3, "increment", 5, "retained", value=2)
    state = fixture.snapshot()
    expect(state["positions"], [[0, 0, 0], [1, 3, 2]])
    expect(state["receipts"], [[1, 4, 3, "increment", 1], [1, 5, 3, "increment", 2]])
    fixture.stop()
    fixture.start(path=fixture.db.with_name("missing.db"))


def lost_selection(fixture):
    fixture.start(hold=0, fault=("after", "manager", 0))
    fixture.send(0, {"op": "increment", "key": 1})
    request = {"op": "select", "position": 0, "expected": 0, "next": 1}
    fixture.manager.send(json.dumps(request).encode())
    fixture.trace.append({"management-sent": request})
    fixture.reached("after", None, 0)
    fixture.stop()
    fixture.start()
    fixture.receive(0, "denied")
    before = fixture.snapshot()
    expect(before["positions"], [[0, 1, 0], [1, 3, 0]])
    fixture.manage("select", "conflict", position=0, expected=0, next=1)
    expect(fixture.snapshot(), before)
    fixture.offer(1, "increment", 1, "accepted", value=1)
    fixture.offer(3, "increment", 1, "accepted", value=1)


if __name__ == "__main__":
    os.umask(0o077)
    for matrix in (handover, delayed_fresh, crash_at_commit, lost_selection):
        with tempfile.TemporaryDirectory(prefix="kernel0-owner-") as tmp:
            with Fixture(Path(tmp)) as case:
                try:
                    matrix(case)
                finally:
                    print(json.dumps({"case": matrix.__name__, "trace": case.trace}), flush=True)
        print(json.dumps({"passed": matrix.__name__}), flush=True)
