"""Exercise the same owner with workers actually started by PR42 gateways."""

from contextlib import ExitStack
import json
import os
from pathlib import Path
import select
import socket
import subprocess
import sys
import tempfile
import time


HERE = Path(__file__).resolve().parent


def worker_entry():
    channel, control, result = map(int, sys.argv[2:5])
    os.dup2(control, 0)
    os.dup2(result, 1)
    os.close(control)
    os.close(result)
    os.execv(sys.executable, [sys.executable, "-I", "-B", HERE / "worker.py", str(channel), sys.argv[5]])


if __name__ == "__main__" and sys.argv[1:2] == ["worker-entry"]:
    worker_entry()

sys.path.insert(0, str(HERE))
from verify_native import ENV, Fixture, expect


class Custody:
    def __init__(self, root, binaries):
        self.root = root
        self.db = root / "custody.db"
        self.controller = binaries / "ases-resource-control"
        self.gateway = binaries / "resource-gateway"
        self.policy = root / "policy.json"
        self.policy.write_text(json.dumps({"administrators": [os.geteuid()], "callers": []}))
        observed = {"observed_at": int(time.time()), "ttl_seconds": 3600, "source": "fixed-fixture"}
        self.call("register_account", account={
            "id": "account", "provider": "local", "payer_ref": "local-only",
            "registration_status": "verified", "credential_status": "working",
            "entitlement_status": "active", "allowed_projects": ["project"], **observed,
        })
        self.call("register_meter", meter={
            "id": "meter", "account": "account", "provider": "local", "product": "fixed-fixture",
            "period": "fixture", "unit": "units", "limit": 100, "chargeable": False, **observed,
        })
        self.revision = self.call("register_environment", environment={
            "id": "local", "account": "account", "provider": "local", "max_parallel": 2, **observed,
        })["catalog_version"]

    def call(self, op, **args):
        output = subprocess.run([self.controller, self.db, "request", "-"], cwd=self.root,
                                input=json.dumps({"op": op, **args}), env=ENV, text=True,
                                capture_output=True, timeout=5, check=True)
        result = json.loads(output.stdout)
        assert result["ok"], result
        return result["result"]

    def reserve(self, job):
        self.call("reserve", proposal={
            "job_id": job, "project_id": "project", "account_id": "account", "environment_id": "local",
            "estimated_wall_seconds": 40, "claims": [{"meter_id": "meter", "amount": 50}],
        }, expected_catalog=self.revision)
        self.call("acknowledge", job_id=job, acknowledgement_id=f"ack-{job}", expected_catalog=self.revision)

    def balance(self, held):
        row = self.call("snapshot")["balances"][0]
        expect(row["active_reserved_remaining"], held)
        expect(row["available"], 100 - held)
        return row


class Launched:
    def __init__(self, custody, job, client, owner_db, cleanup):
        self.custody = custody
        self.job = job
        self.launch_id = f"launch-{job}"
        self.endpoint = custody.root / f"{job}.sock"
        custody.reserve(job)
        control_in, control_out = os.pipe()
        result_in, result_out = os.pipe()
        cleanup.callback(client.close)
        self.commands = cleanup.enter_context(os.fdopen(control_out, "wb", buffering=0))
        self.results = cleanup.enter_context(os.fdopen(result_in, "rb", buffering=0))
        profile = custody.root / f"{job}.json"
        marker = {
            "program": sys.executable,
            "args": ["-I", "-B", str(HERE / "integrated.py"), "worker-entry",
                     str(client.fileno()), str(control_in), str(result_out), str(owner_db)],
            "cwd": str(custody.root), "env": ENV, "account_id": "account",
            "project_id": "project", "environment_id": "local",
        }
        profile.write_text(json.dumps(marker))
        try:
            self.gateway = subprocess.Popen(
                [custody.gateway, custody.db, self.endpoint, custody.policy, custody.controller, profile],
                cwd=custody.root, env=ENV, pass_fds=(client.fileno(), control_in, result_out),
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        finally:
            os.close(control_in)
            os.close(result_out)
            client.close()
        cleanup.callback(self.stop_gateway)
        expires = time.monotonic() + 5
        while not self.endpoint.exists():
            if self.gateway.poll() is not None or time.monotonic() >= expires:
                raise AssertionError("the PR42 fixture gateway did not start")
            time.sleep(0.01)
        expect(self.request("local_launch", expected_catalog=custody.revision)["state"], "running")
        ready = self.read()
        assert ready["ready"] and ready["database_open_denied"]
        start = self.events("LAUNCH_STARTED_OBSERVED")
        assert len(start) == 1
        self.started = start[0]
        self.identity = self.started["payload"]["process"]
        expect(self.identity["pid"], ready["pid"])
        raw = Path(f"/proc/{ready['pid']}/stat").read_text()
        expect(self.identity["start_token"], raw[raw.rindex(")") + 1:].split()[19])

    def stop_gateway(self):
        if self.gateway.poll() is None:
            self.gateway.kill()
        self.gateway.communicate(timeout=5)

    def events(self, kind):
        return [item for item in self.custody.call("events", job_id=self.job)["events"] if item["kind"] == kind]

    def request(self, op, **args):
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as channel:
            channel.settimeout(5)
            channel.connect(str(self.endpoint))
            channel.sendall(json.dumps({"op": op, "job_id": self.job, "launch_id": self.launch_id, **args}).encode())
            channel.shutdown(socket.SHUT_WR)
            with channel.makefile("rb") as stream:
                output = json.load(stream)
        assert output["ok"], output
        return output["result"]

    def read(self):
        assert select.select([self.results], [], [], 5)[0], "profile worker did not reply"
        return json.loads(self.results.readline())

    def offer(self, key, status, **extra):
        self.commands.write(json.dumps({"send": {"op": "increment", "key": key}}).encode() + b"\n")
        expect(self.read(), {"sent": True})
        self.commands.write(b'{"receive":true}\n')
        result = self.read()
        expect(result, {"status": status, **extra})
        return result

    def finish(self):
        stopped = self.request("local_stop", stop_id=f"stop-{self.job}")
        expect(stopped["state"], "exit_observed")
        exits = self.events("LAUNCH_EXIT_OBSERVED")
        assert len(exits) == 1
        expect(exits[0]["payload"]["process"], self.identity)
        expect(self.request("local_finalize", outcome="completed")["finalization"], "CLOSED")
        return exits[0]


def trial(root, binaries):
    with ExitStack() as cleanup:
        owner = Fixture(root)
        cleanup.callback(owner.__exit__)
        subprocess.run([sys.executable, "-I", "-B", HERE / "owner.py", "init", owner.db],
                       cwd=root, env=ENV, check=True, timeout=5)
        clients = []
        for _ in range(5):
            client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            owner.ends.append(server)
            clients.append(cleanup.enter_context(client))
        owner.manager = clients[0]
        owner.manager.settimeout(5)
        clients[3].close()
        clients[4].close()
        owner.start()
        custody = Custody(root, binaries)
        x = Launched(custody, "x", clients[1], owner.db, cleanup)
        x_first = x.offer(0, "accepted", value=1)
        expect(x.request("local_launch", expected_catalog=custody.revision)["state"], "running")
        assert len(x.events("LAUNCH_INTENT")) == len(x.events("LAUNCH_STARTED_OBSERVED")) == 1
        y = Launched(custody, "y", clients[2], owner.db, cleanup)
        pre = y.offer(1, "denied")
        held_before = custody.balance(100)
        owner.manage("select", "selected", position=0, expected=0, next=1)
        held_after = custody.balance(100)
        expect(held_after, held_before)
        for launched in (x, y):
            expect(launched.request("local_poll")["state"], "running")
            assert not launched.events("LAUNCH_EXIT_OBSERVED")
        x_stale = x.offer(1, "denied")
        x_replay = x.offer(0, "retained", value=1)
        y_first = y.offer(1, "accepted", value=2)
        x_exit = x.finish()
        held_after_x_exit = custody.balance(50)
        y_continues = y.offer(2, "accepted", value=3)
        y_exit = y.finish()
        available_after_both = custody.balance(0)
        selected = owner.snapshot()
        expect(selected["positions"], [[0, 1, 3], [1, 3, 0]])
        expect(selected["receipts"], [[0, 0, 0, "increment", 1], [0, 1, 1, "increment", 2],
                                      [0, 2, 1, "increment", 3]])
        return {"x_started": x.started, "y_started": y.started, "x_exit": x_exit, "y_exit": y_exit,
                "offers": [x_first, pre, x_stale, x_replay, y_first, y_continues],
                "selected": selected, "balances": [held_before, held_after, held_after_x_exit,
                                                    available_after_both]}


if __name__ == "__main__":
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="kernel0-integrated-") as temporary:
        print(json.dumps(trial(Path(temporary), Path(sys.argv[1]).resolve(strict=True)), sort_keys=True))
