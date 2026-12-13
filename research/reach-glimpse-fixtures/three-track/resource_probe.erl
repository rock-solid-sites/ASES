-module(resource_probe).
-export([run/0]).
run() ->
    A = cross_ffi:start(), B = cross_ffi:start(), Alias = A,
    true = A =/= B, true = Alias =:= A,
    Parent = self(), Tracer = spawn(fun() -> collect([]) end),
    lists:foreach(fun(P) -> 1 = erlang:trace(P,true,[send,'receive',{tracer,Tracer}]) end,[Parent,A,B]),
    -1 = cross_ffi:read_value(A), -1 = cross_ffi:read_value(B),
    nil = cross_ffi:send_value(A,37),
    37 = cross_ffi:read_value(Alias), -1 = cross_ffi:read_value(B),
    nil = cross_ffi:send_value(B,59),
    59 = cross_ffi:read_value(B), -1 = cross_ffi:read_value(A),
    nil = cross_ffi:send_value(A,11), nil = cross_ffi:send_value(A,22),
    22 = cross_ffi:read_value(A), -1 = cross_ffi:read_value(A),
    lists:foreach(fun(P) ->
        Ref = erlang:trace_delivered(P),
        receive {trace_delivered,P,Ref} -> ok after 5000 -> error(trace_timeout) end
    end,[Parent,A,B]),
    lists:foreach(fun(P) -> erlang:trace(P,false,[all]) end,[Parent,A,B]),
    Tracer ! {dump,Parent},
    Events = receive {events,E} -> E after 5000 -> error(collector_timeout) end,
    true = lists:member({trace,Parent,send,{put,37},A},Events),
    true = lists:member({trace,A,'receive',{put,37}},Events),
    false = lists:member({trace,B,'receive',{put,37}},Events),
    true = lists:member({trace,Parent,send,{put,59},B},Events),
    true = lists:member({trace,B,'receive',{put,59}},Events),
    Requests = [{P,R} || {trace,S,send,{get,From,R},P} <- Events,S=:=Parent,From=:=Parent,(P=:=A orelse P=:=B)],
    8 = length(Requests),
    true = lists:all(fun({P,R}) ->
        lists:member({trace,P,'receive',{get,Parent,R}},Events) andalso
        lists:any(fun({trace,Sender,send,{Ref,_},Dest}) -> Sender=:=P andalso Ref=:=R andalso Dest=:=Parent; (_) -> false end,Events) andalso
        lists:any(fun({trace,Recv,'receive',{Ref,_}}) -> Recv=:=Parent andalso Ref=:=R; (_) -> false end,Events)
    end,Requests),
    io:format("actor_a=~p actor_b=~p alias=~p requests=~p events=~p~n",[A,B,Alias,length(Requests),length(Events)]),
    io:format("TRACE ~tp~n",[Events]),
    nil = cross_ffi:stop(A), nil = cross_ffi:stop(B),
    io:format("RESOURCE_CONTROLS_PASS~n"), ok.
collect(Events) ->
    receive {dump,Parent} -> Parent ! {events,lists:reverse(Events)};
            Event -> collect([Event|Events])
    end.
