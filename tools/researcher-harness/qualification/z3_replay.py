import ctypes as C, pathlib, sys, hashlib, time
z=C.CDLL('/lib/x86_64-linux-gnu/libz3.so.4')
P=C.c_void_p
z.Z3_get_full_version.restype=C.c_char_p
z.Z3_mk_config.restype=P
z.Z3_set_param_value.argtypes=[P,C.c_char_p,C.c_char_p]
z.Z3_mk_context.argtypes=[P]; z.Z3_mk_context.restype=P
z.Z3_del_config.argtypes=[P]; z.Z3_del_context.argtypes=[P]
z.Z3_eval_smtlib2_string.argtypes=[P,C.c_char_p]; z.Z3_eval_smtlib2_string.restype=C.c_char_p
ERR=C.CFUNCTYPE(None,P,C.c_int)
z.Z3_set_error_handler.argtypes=[P,ERR]
errors=[]
@ERR
def error(ctx, code): errors.append(code)
file=pathlib.Path(sys.argv[1]); data=file.read_bytes(); cfg=z.Z3_mk_config(); z.Z3_set_param_value(cfg,b'timeout',b'5000'); ctx=z.Z3_mk_context(cfg); z.Z3_del_config(cfg); z.Z3_set_error_handler(ctx,error)
t=time.monotonic(); result=z.Z3_eval_smtlib2_string(ctx,data); elapsed=time.monotonic()-t
print('version:',z.Z3_get_full_version().decode(),file=sys.stderr); print('sha256:',hashlib.sha256(data).hexdigest(),file=sys.stderr); print('elapsed_seconds:',elapsed,file=sys.stderr)
print(result.decode() if result else '',end=''); z.Z3_del_context(ctx)
if errors: print('Z3 errors:',errors,file=sys.stderr); sys.exit(2)
