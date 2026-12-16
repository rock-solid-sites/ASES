#!/usr/bin/env python3
"""Exclusive research-run staging and one-shot launch claims.

Stage reads a JSON object {"files":{"fixture.json":"...", "dispatch.py":"..."}}
from stdin. It prints the fresh absolute run directory. No implicit resume.
Launch: run_stage.py launch RUN SLOT ENTRY [args...]
Use run-relative paths in dispatchers; the guard is not a sandbox for scripts.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import uuid

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")
MANIFEST = ".stage-manifest.json"

def name(value):
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise ValueError(f"invalid name: {value!r}")
    return value

def sha(data):
    return hashlib.sha256(data).hexdigest()

def exclusive_write(path, data):
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())

def stage(root, label, files, run_id=None):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("root is not a directory")
    name(label)
    if not isinstance(files, dict) or not files:
        raise ValueError("files must be a nonempty object")
    payload = {}
    for key, value in files.items():
        name(key)
        if not isinstance(value, str):
            raise ValueError("file contents must be strings")
        payload[key] = value.encode("utf-8")
    rid = name(run_id) if run_id is not None else name(label + "-" + uuid.uuid4().hex)
    run = root / rid
    # Atomic reservation. Existing directories, files and symlinks all fail.
    run.mkdir(mode=0o700, exist_ok=False)
    # A partial stage remains reserved, but cannot launch without its manifest.
    for key, value in payload.items():
        exclusive_write(run / key, value)
    manifest = {"version": 1, "run_id": rid, "label": label,
                "files": {key: sha(value) for key, value in payload.items()}}
    exclusive_write(run / MANIFEST, json.dumps(manifest, sort_keys=True).encode())
    return run

def launch(run, slot, entry, args):
    name(slot); name(entry)
    if run.is_symlink():
        raise ValueError("run path is a symlink")
    run = run.resolve(strict=True)
    manifest = json.loads((run / MANIFEST).read_text())
    if manifest["version"] != 1 or manifest["run_id"] != run.name:
        raise ValueError("manifest identity mismatch")
    for key, expected in manifest["files"].items():
        name(key)
        path = run / key
        if path.is_symlink() or not path.is_file() or sha(path.read_bytes()) != expected:
            raise ValueError(f"staged file changed: {key}")
    if entry not in manifest["files"] or not entry.endswith(".py"):
        raise ValueError("entry must be a staged Python file")
    # A claimed slot is never implicitly rerun, including after failure.
    exclusive_write(run / (".launch-" + slot + ".json"),
                    json.dumps({"entry": entry, "args": args}).encode())
    os.chdir(run)
    os.execv(sys.executable, [sys.executable, str(run / entry), *args])

def self_test():
    script = str(Path(__file__).resolve())
    with tempfile.TemporaryDirectory(prefix="ases-stage-test-") as tmp:
        root = Path(tmp)
        files = {"fixture.json": '{"value":1}', "dispatch.py":
                 "from pathlib import Path\nPath('result.txt').write_text('ok')\n"}
        def invoke(*args, data=None):
            return subprocess.run([sys.executable, script, *args],
                                  input=data, text=True, capture_output=True)
        request = json.dumps({"files": files})
        a = invoke("stage", tmp, "phase40", data=request)
        b = invoke("stage", tmp, "phase40", data=request)
        assert a.returncode == b.returncode == 0 and a.stdout != b.stdout
        run = Path(a.stdout.strip())
        snapshot = {p.name: p.read_bytes() for p in run.iterdir()}
        collision = invoke("stage", tmp, "phase40", "--run-id", run.name,
                           data=json.dumps({"files":{"fixture.json":"overwrite"}}))
        assert collision.returncode != 0
        assert snapshot == {p.name: p.read_bytes() for p in run.iterdir()}
        # Concurrent explicit identity: exactly one reservation wins.
        cmd = [sys.executable, script, "stage", tmp, "race", "--run-id", "race-fixed"]
        procs = [subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True) for _ in range(8)]
        for proc in procs:
            proc.stdin.write(request); proc.stdin.close()
        for proc in procs:
            proc.wait()
        assert sum(proc.returncode == 0 for proc in procs) == 1
        assert (root / "race-fixed" / "fixture.json").read_text() == files["fixture.json"]
        target = root / "symlink-target"; target.mkdir()
        (root / "occupied").symlink_to(target, target_is_directory=True)
        assert invoke("stage", tmp, "phase40", "--run-id", "occupied", data=request).returncode != 0
        assert not list(target.iterdir())
        bad = invoke("stage", tmp, "bad", "--run-id", "bad-path",
                     data=json.dumps({"files":{"../escaped":"bad"}}))
        assert bad.returncode != 0 and not (root / "bad-path").exists()
        incomplete = root / "incomplete"; incomplete.mkdir()
        assert invoke("launch", str(incomplete), "one", "dispatch.py").returncode != 0
        assert invoke("launch", str(run), "one", "dispatch.py").returncode == 0
        assert (run / "result.txt").read_text() == "ok"
        (run / "result.txt").write_text("preserve")
        assert invoke("launch", str(run), "one", "dispatch.py").returncode != 0
        assert (run / "result.txt").read_text() == "preserve"
        (run / "fixture.json").write_text("tamper")
        assert invoke("launch", str(run), "two", "dispatch.py").returncode != 0
        assert not (run / ".launch-two.json").exists()
    print("PASS: fresh identity, collision preservation, concurrent reservation, symlink, traversal, incomplete stage, one-shot launch, tampered input")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    s = sub.add_parser("stage"); s.add_argument("root", type=Path); s.add_argument("label")
    s.add_argument("--run-id")
    l = sub.add_parser("launch"); l.add_argument("run", type=Path); l.add_argument("slot")
    l.add_argument("entry"); l.add_argument("args", nargs=argparse.REMAINDER)
    sub.add_parser("self-test")
    a = parser.parse_args()
    try:
        if a.action == "stage":
            print(stage(a.root, a.label, json.load(sys.stdin)["files"], a.run_id))
        elif a.action == "launch":
            launch(a.run, a.slot, a.entry, a.args)
        else:
            self_test()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
