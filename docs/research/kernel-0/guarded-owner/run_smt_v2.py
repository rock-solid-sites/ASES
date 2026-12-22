"""Replay SMT-LIB inputs with the local Z3 shared library; exact result gate."""
import ctypes as c
import ctypes.util
import json
from pathlib import Path


lib = c.CDLL(ctypes.util.find_library("z3") or "libz3.so.4")
lib.Z3_mk_config.restype = c.c_void_p
lib.Z3_mk_context.argtypes = [c.c_void_p]
lib.Z3_mk_context.restype = c.c_void_p
lib.Z3_del_config.argtypes = [c.c_void_p]
lib.Z3_del_context.argtypes = [c.c_void_p]
lib.Z3_eval_smtlib2_string.argtypes = [c.c_void_p, c.c_char_p]
lib.Z3_eval_smtlib2_string.restype = c.c_char_p
lib.Z3_get_full_version.restype = c.c_char_p


def check(path, expected):
    cfg = lib.Z3_mk_config()
    ctx = lib.Z3_mk_context(cfg)
    lib.Z3_del_config(cfg)
    try:
        result = lib.Z3_eval_smtlib2_string(ctx, Path(path).read_bytes()).decode().split()
        assert result == expected, (path, result, expected)
        return result
    finally:
        lib.Z3_del_context(ctx)


if __name__ == "__main__":
    print(json.dumps({"solver": lib.Z3_get_full_version().decode(),
                      "composition-standard-v2": check("composition-standard-v2.smt2", ["unsat"] * 8 + ["sat", "sat", "unsat", "sat", "sat"]),
                      "selection-frame-v2": check("selection-frame-v2.smt2", ["unsat", "sat", "sat", "sat", "sat", "sat"])}, sort_keys=True))
