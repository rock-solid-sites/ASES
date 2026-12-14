"""Disposable owner-local Work Unit realization for provisioned routes."""

import argparse
import fcntl
import json
from pathlib import Path
import selectors
import signal
import socket
import sqlite3


# The supervisor binds a permanently distinct channel to each route.
POSITION = (0, 0, 0, 1)
OPERATIONS = {"increment", "claim"}
REQUEST_LIMIT = 512
SCHEMA = """
CREATE TABLE config(profile TEXT PRIMARY KEY CHECK(profile='guarded-owner-v1'));
INSERT INTO config VALUES ('guarded-owner-v1');
CREATE TABLE position(id INTEGER PRIMARY KEY, route INTEGER NOT NULL, value INTEGER NOT NULL,
  CHECK((id=0 AND route BETWEEN 0 AND 2) OR (id=1 AND route=3)), CHECK(value>=0));
INSERT INTO position VALUES (0, 0, 0), (1, 3, 0);
CREATE TABLE receipt(position INTEGER NOT NULL REFERENCES position(id),
  request INTEGER NOT NULL CHECK(request BETWEEN 0 AND 9999),
  route INTEGER NOT NULL, operation TEXT NOT NULL CHECK(operation IN ('increment','claim')),
  result INTEGER NOT NULL, PRIMARY KEY(position, request),
  CHECK((position=0 AND route BETWEEN 0 AND 2) OR (position=1 AND route=3)));
CREATE TABLE claim(singleton INTEGER PRIMARY KEY CHECK(singleton=1),
  position INTEGER NOT NULL, request INTEGER NOT NULL, settled INTEGER NOT NULL CHECK(settled IN (0,1)),
  FOREIGN KEY(position, request) REFERENCES receipt(position, request));
"""


def response(status, **fields):
    return {"status": status, **fields}


def receive(channel):
    raw, _, flags, _ = channel.recvmsg(REQUEST_LIMIT)
    if not raw:
        return None
    if flags & socket.MSG_TRUNC:
        return {}
    try:
        result = json.loads(raw)
    except (ValueError, UnicodeError, RecursionError):
        return {}
    return result if isinstance(result, dict) else {}


def valid_key(key):
    return type(key) is int and 0 <= key <= 9999


def initialize(path):
    with path.open("xb"):
        pass
    database = sqlite3.connect(path)
    try:
        database.execute("PRAGMA foreign_keys=ON")
        database.executescript("BEGIN IMMEDIATE;\n" + SCHEMA + "\nCOMMIT;")
    finally:
        database.close()


class Owner:
    def __init__(self, path, fault):
        self.db = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, isolation_level=None)
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("PRAGMA foreign_keys=ON")
        if (self.db.execute("PRAGMA quick_check").fetchall() != [("ok",)]
                or self.db.execute("PRAGMA foreign_key_check").fetchone() is not None
                or self.db.execute("SELECT profile FROM config").fetchall() != [("guarded-owner-v1",)]
                or self.db.execute("SELECT id FROM position ORDER BY id").fetchall() != [(0,), (1,)]):
            raise ValueError("unqualified owner state")
        self.fault = fault

    def fault_at(self, stage, route, key, result):
        is_change = result["status"] in ("accepted", "selected")
        if self.fault == (stage, route, key) and is_change:
            print(json.dumps({"fault": stage, "route": route, "key": key}), flush=True)
            while True:
                signal.pause()

    def apply(self, route, request):
        fault_key = request.get("position") if route is None else request.get("key")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            result = self.manage(request) if route is None else self.offer(route, request)
            self.fault_at("before", route, fault_key, result)
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise
        self.fault_at("after", route, fault_key, result)
        return result

    def offer(self, route, request):
        op, key = request.get("op"), request.get("key")
        if (set(request) != {"op", "key"} or type(op) is not str
                or op not in OPERATIONS or not valid_key(key)):
            return response("bad-request")
        position = POSITION[route]
        found = self.history(position, key)
        if found is not None:
            if found[:2] == (route, op):
                return response("retained", value=found[2])
            return response("conflict")
        current, value = self.db.execute(
            "SELECT route,value FROM position WHERE id=?", (position,)).fetchone()
        if current != route:
            return response("denied")
        if op == "claim" and self.db.execute("SELECT 1 FROM claim").fetchone() is not None:
            return response("denied")
        result = value + 1 if op == "increment" else 0
        self.db.execute("INSERT INTO receipt VALUES (?,?,?,?,?)", (position, key, route, op, result))
        if op == "increment":
            self.db.execute("UPDATE position SET value=? WHERE id=?", (result, position))
        else:
            self.db.execute("INSERT INTO claim VALUES (1,?,?,0)", (position, key))
        return response("accepted", value=result)

    def history(self, position, key):
        return self.db.execute(
            "SELECT route,operation,result FROM receipt WHERE position=? AND request=?",
            (position, key)).fetchone()

    def manage(self, request):
        op, position, key = request.get("op"), request.get("position"), request.get("key")
        if op == "snapshot" and set(request) == {"op"}:
            return response("observed",
                            positions=self.db.execute("SELECT * FROM position ORDER BY id").fetchall(),
                            receipts=self.db.execute(
                                "SELECT * FROM receipt ORDER BY position,request").fetchall(),
                            claim=self.db.execute(
                                "SELECT position,request,settled FROM claim").fetchone())
        if type(position) is not int or position not in (0, 1):
            return response("bad-request")
        if op == "select" and set(request) == {"op", "position", "expected", "next"}:
            expected, target = request["expected"], request["next"]
            if (type(expected) is not int or type(target) is not int
                    or not 0 <= expected < target < len(POSITION)
                    or POSITION[expected] != position or POSITION[target] != position):
                return response("denied")
            update = self.db.execute("UPDATE position SET route=? WHERE id=? AND route=?",
                                     (target, position, expected))
            return response("selected" if update.rowcount == 1 else "conflict")
        if set(request) != {"op", "position", "key"} or not valid_key(key):
            return response("bad-request")
        if op == "history":
            item = self.history(position, key)
            return response("absent") if item is None else response("retained", binding=item)
        if op == "settle":
            claim = self.db.execute("SELECT settled FROM claim WHERE position=? AND request=?",
                                    (position, key)).fetchone()
            if claim is None:
                return response("denied")
            if claim[0]:
                return response("retained")
            self.db.execute("UPDATE claim SET settled=1 WHERE singleton=1")
            return response("settled")
        return response("bad-request")


def serve(path, fds, hold, fault):
    lock_path = path.with_suffix(".lock")
    with lock_path.open("a") as lock, selectors.DefaultSelector() as selector:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        owner = Owner(path, fault)
        channels = [socket.socket(fileno=fd) for fd in fds]
        try:
            selector.register(channels[0], selectors.EVENT_READ, None)
            for route, channel in enumerate(channels[1:]):
                # Fixture controls delivery here, before the real decision.
                if route != hold:
                    selector.register(channel, selectors.EVENT_READ, route)
            print(json.dumps({"ready": True}), flush=True)
            while selector.get_map():
                for key, _ in selector.select():
                    request = receive(key.fileobj)
                    if request is None:
                        selector.unregister(key.fileobj)
                        continue
                    result = owner.apply(key.data, request)
                    try:
                        key.fileobj.sendall(json.dumps(result, sort_keys=True).encode())
                    except BrokenPipeError:
                        selector.unregister(key.fileobj)
        finally:
            owner.db.close()
            for channel in channels:
                channel.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("init", "serve"))
    parser.add_argument("path", type=Path)
    parser.add_argument("fds", type=int, nargs="*")
    parser.add_argument("--hold", type=int, choices=range(4))
    parser.add_argument("--fault", nargs=3, metavar=("STAGE", "ROUTE", "KEY"))
    args = parser.parse_args()
    path = args.path.resolve()
    if args.mode == "init":
        initialize(path)
    elif len(args.fds) == len(POSITION) + 1 and len(set(args.fds)) == len(args.fds):
        fault = None
        if args.fault:
            stage, route, key = args.fault
            fault = (stage, None if route == "manager" else int(route), int(key))
        serve(path, args.fds, args.hold, fault)
    else:
        parser.error("serve needs the management and four worker descriptors")


if __name__ == "__main__":
    main()
