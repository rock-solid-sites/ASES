-module(effects_ffi).
-export([put_a/1, put_b/1, take_a/0, take_b/0, fail_b/0, mystery/0, observe/8]).
put_a(X) -> erlang:put(a,X), X.
put_b(X) -> erlang:put(b,X), X.
take_a() -> V=erlang:get(a), erlang:put(a,-1), V.
take_b() -> V=erlang:get(b), erlang:put(b,-1), V.
fail_b() -> erlang:error(probe_failure).
mystery() -> V=erlang:get(a), erlang:put(a,-1), V.
observe(Name,B,C,Rev,A,Z,X,F) ->
    erlang:put(a,A), erlang:put(b,Z),
    {Kind,P,Q}=try F() of {W,R}->{ok,W,R} catch error:probe_failure->{fail,0,0} end,
    io:format("OBS ~s ~p ~p ~p ~p ~p ~p ~p ~p ~p ~p ~p~n",[Name,B,C,Rev,A,Z,X,Kind,P,Q,erlang:get(a),erlang:get(b)]),
    nil.
