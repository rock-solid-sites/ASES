"""Fixed test worker with exactly one inherited authority channel."""

import ctypes
import errno
import json
import os
import socket
import sys


def restrict():
    """Allow pipe and inherited-channel I/O, with no new file or socket opens."""
    lib = ctypes.CDLL("libseccomp.so.2")
    lib.seccomp_init.argtypes = [ctypes.c_uint32]
    lib.seccomp_init.restype = ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    lib.seccomp_syscall_resolve_name.restype = ctypes.c_int
    lib.seccomp_rule_add.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint]
    lib.seccomp_load.argtypes = [ctypes.c_void_p]
    lib.seccomp_release.argtypes = [ctypes.c_void_p]
    ctx = lib.seccomp_init(0x00050000 | errno.EPERM)
    if not ctx:
        raise OSError("seccomp initialization failed")
    try:
        for name in ("read", "write", "close", "lseek", "fstat", "newfstatat",
                     "recvfrom", "sendto", "brk", "mmap", "munmap", "mprotect", "mremap",
                     "futex", "rt_sigreturn", "exit", "exit_group"):
            number = lib.seccomp_syscall_resolve_name(name.encode())
            if number < 0 or lib.seccomp_rule_add(ctx, 0x7fff0000, number, 0) != 0:
                raise OSError(f"seccomp cannot allow {name}")
        ret = lib.seccomp_load(ctx)
        if ret != 0:
            raise OSError(-ret, "seccomp filter did not load")
    finally:
        lib.seccomp_release(ctx)


def emit(event):
    print(json.dumps(event, sort_keys=True), flush=True)


def main():
    fd = int(sys.argv[1])
    path = sys.argv[2]
    channel = socket.socket(fileno=fd)
    pid = os.getpid()
    # Record actual inventory before applying the filter. The listing's own
    # transient directory fd is excluded by rechecking descriptor validity.
    descriptors = []
    for name in os.listdir("/proc/self/fd"):
        try:
            os.fstat(int(name))
        except OSError as error:
            if error.errno != errno.EBADF:
                raise
        else:
            descriptors.append(int(name))
    if set(descriptors) != {0, 1, 2, fd}:
        raise RuntimeError("unexpected worker descriptors")
    restrict()
    for mode in (os.O_RDONLY, os.O_WRONLY):
        try:
            leaked = os.open(path, mode)
        except OSError as error:
            if error.errno != errno.EPERM:
                raise
        else:
            os.close(leaked)
            raise RuntimeError("worker has database access")
    emit({"ready": True, "pid": pid, "database_open_denied": True,
          "descriptors": sorted(descriptors)})
    for line in sys.stdin:
        command = json.loads(line)
        if "send" in command:
            value = command["send"]
            raw = value.encode() if isinstance(value, str) else json.dumps(value).encode()
            channel.sendall(raw)
            emit({"sent": True})
        elif command.get("receive"):
            emit(json.loads(channel.recv(65536)))
        else:
            return
    channel.close()


if __name__ == "__main__":
    main()
