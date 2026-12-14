-module(actor_probe).
-export([main/0]).
%% Single-process volatile state and token ledger. Commit and ledger update
%% are one receive-handler transition, NOT a durable transaction.
start() -> spawn(fun() -> server(0, #{}) end).
server(V,L) ->
    receive
        {rpc,From,Ref,Op} ->
            {Reply,NV,NL}=transition(Op,V,L),
            From ! {reply,Ref,Reply},
            server(NV,NL);
        {held_commit,From,Ref,Id,Controller} ->
            {Reply,NV,NL}=transition({commit,Id},V,L),
            Controller ! {committed,Ref,Reply},
            %% No reply emitted until controller explicitly releases it.
            receive {release,Ref} -> From ! {reply,Ref,Reply} end,
            server(NV,NL);
        stop -> ok
    end.
transition(read,V,L) -> {V,V,L};
transition({write,X},_,L) -> {ok,X,L};
transition(increment,V,L) -> {ok,V+1,L};
transition({prepare,Id},V,L) ->
    case maps:get(Id,L,absent) of
        absent -> {prepared,V,L#{Id=>prepared}};
        S -> {S,V,L}
    end;
transition({commit,Id},V,L) ->
    case maps:get(Id,L,absent) of
        prepared -> {committed,V+1,L#{Id=>committed}};
        S -> {S,V,L}
    end;
transition({cancel,Id},V,L) ->
    case maps:get(Id,L,absent) of
        prepared -> {cancelled,V,L#{Id=>cancelled}};
        committed -> {too_late,V,L};
        S -> {S,V,L}
    end;
transition({fail,Id},V,L) ->
    case maps:get(Id,L,absent) of
        prepared -> {failed,V,L#{Id=>failed}};
        committed -> {too_late,V,L};
        S -> {S,V,L}
    end;
transition({status,Id},V,L) -> {maps:get(Id,L,absent),V,L}.
rpc(P,Op) ->
    R=make_ref(), P ! {rpc,self(),R,Op},
    receive {reply,R,V}->V after 3000->erlang:error({timeout,Op}) end.
worker(P,Local) ->
    receive
        {step,Parent,read} -> N=rpc(P,read), Parent!{done,self(),N},worker(P,N);
        {step,Parent,write} -> ok=rpc(P,{write,Local+1}),Parent!{done,self(),ok},worker(P,Local);
        {step,Parent,increment} -> ok=rpc(P,increment),Parent!{done,self(),ok},worker(P,Local);
        stop -> ok
    end.
step(P,Op) ->
    P!{step,self(),Op},
    receive {done,P,R}->R after 3000->erlang:error(worker_timeout) end.
perms([])->[[]];
perms(L)->[[X|T] || X<-L,T<-perms(L--[X])].
valid(S)-> before(lr,lw,S) andalso before(rr,rw,S).
before(A,B,S)->lists:member(A,lists:takewhile(fun(X)->X=/=B end,S)).
schedule(Mode,Relation,S) ->
    A=start(),B=case Relation of same->A;distinct->start() end,
    L=spawn(fun()->worker(A,undefined) end),R=spawn(fun()->worker(B,undefined) end),
    Results=lists:map(fun(E)->case E of
        lr->step(L,read);lw->step(L,write);
        rr->step(R,read);rw->step(R,write);
        li->step(L,increment);ri->step(R,increment)
    end end,S),
    VA=rpc(A,read),VB=rpc(B,read),
    io:format("SCHED ~p ~p ~w ~w ~p ~p~n",[Mode,Relation,S,Results,VA,VB]),
    L!stop,R!stop,A!stop,B!stop.
lifecycle(S) ->
    P=start(),Id=token,
    Results=[rpc(P,{Op,Id}) || Op<-S],
    State=rpc(P,{status,Id}),V=rpc(P,read),
    io:format("LIFE ~w ~w ~p ~p~n",[S,Results,State,V]),P!stop.
lost_reply() ->
    P=start(),Id=token,prepared=rpc(P,{prepare,Id}),
    Parent=self(),Ref=make_ref(),
    {Client,Monitor}=spawn_monitor(fun()->
        P ! {held_commit,self(),Ref,Id,Parent},
        receive {reply,Ref,_}->Parent!unexpected_reply end
    end),
    receive {committed,Ref,committed}->ok after 3000->erlang:error(commit_timeout) end,
    exit(Client,kill),
    receive {'DOWN',Monitor,process,Client,killed}->ok after 3000->erlang:error(down_timeout) end,
    P!{release,Ref},
    %% Client never obtained a receipt. A retry of the same token is idempotent
    %% while the volatile owner and its ledger survive.
    Status=rpc(P,{status,Id}),Retry=rpc(P,{commit,Id}),Cancel=rpc(P,{cancel,Id}),V=rpc(P,read),
    io:format("LOST ~p ~p ~p ~p~n",[Status,Retry,Cancel,V]),P!stop.
owner_loss() ->
    P=start(),Ref=monitor(process,P),prepared=rpc(P,{prepare,token}),committed=rpc(P,{commit,token}),
    exit(P,kill),
    receive {'DOWN',Ref,process,P,killed}->ok after 3000->erlang:error(owner_timeout) end,
    Q=start(),Status=rpc(Q,{status,token}),V=rpc(Q,read),
    io:format("OWNER ~p ~p~n",[Status,V]),Q!stop.
main() ->
    [schedule(split,Rel,S)||Rel<-[same,distinct],S<-perms([lr,lw,rr,rw]),valid(S)],
    [schedule(atomic,Rel,S)||Rel<-[same,distinct],S<-[[li,ri],[ri,li]]],
    %% Prepare precedes every event. Commit/cancel/fail order varies;
    %% retry commit and query after each sequence.
    [lifecycle([prepare|S]++[commit,status])||S<-perms([commit,cancel,fail])],
    lost_reply(),owner_loss(),halt(0).
