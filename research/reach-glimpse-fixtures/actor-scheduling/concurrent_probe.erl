-module(concurrent_probe).
-export([main/0]).
%% Actual concurrent senders. One owner has a shared admission budget.
%% Every transition has an owner-local sequence and an explicit request label.
owner(Parent,Capacity,A,B,Ledger,Seq) ->
    receive
        {request,Client,Label,Id,Op,Resource} ->
            {Reply,NC,NA,NB,NL}=transition(Capacity,A,B,Ledger,Id,Op,Resource),
            NS=Seq+1,
            Parent!{event,NS,Label,Reply,NC,NA,NB},
            Client!{result,Label,Reply},
            owner(Parent,NC,NA,NB,NL,NS);
        {snapshot,From,Ref} -> From!{snapshot,Ref,Capacity,A,B,Ledger},owner(Parent,Capacity,A,B,Ledger,Seq);
        stop -> ok
    end.
transition(C,A,B,L,Id,Op,Resource) ->
    S=maps:get(Id,L),
    case {Op,S,C} of
        {commit,prepared,N} when N>0 ->
            {NA,NB}=case Resource of a->{A+1,B};b->{A,B+1} end,
            {committed,C-1,NA,NB,L#{Id=>committed}};
        {commit,prepared,0} -> {denied,C,A,B,L#{Id=>denied}};
        {cancel,prepared,_} -> {cancelled,C,A,B,L#{Id=>cancelled}};
        {cancel,committed,_} -> {too_late,C,A,B,L};
        _ -> {S,C,A,B,L}
    end.
client(Parent,P,Label,Id,Op,R) ->
    Parent!{ready,self()},
    receive go -> P!{request,self(),Label,Id,Op,R} end,
    receive {result,Label,Reply}->Parent!{done,self(),Label,Reply} after 3000->erlang:error(timeout) end.
request(P,Label,Id,Op,R) ->
    P!{request,self(),Label,Id,Op,R},
    receive {result,Label,Reply}->Reply after 3000->erlang:error(timeout) end.
event() ->
    receive {event,S,L,Reply,C,A,B}->{S,L,Reply,C,A,B} after 3000->erlang:error(event_timeout) end.
run(I,Relation,Capacity,Kind) ->
    Parent=self(),
    P=spawn(fun()->owner(Parent,Capacity,0,0,#{l=>prepared,r=>prepared},0) end),
    RR=case Relation of same->a;distinct->b end,
    Specs=case Kind of
        commit_only -> [{lc,l,commit,a},{rc,r,commit,RR}];
        race -> [{lc,l,commit,a},{lx,l,cancel,a},{rc,r,commit,RR},{rx,r,cancel,RR}]
    end,
    Clients=[spawn(fun()->client(Parent,P,L,Id,Op,R) end)||{L,Id,Op,R}<-Specs],
    [receive {ready,C}->ok after 3000->erlang:error(ready_timeout) end||C<-Clients],
    %% No acknowledgements between releases. Owner receives actual concurrent
    %% client requests in its mailbox order.
    [C!go||C<-Clients],
    Replies=[receive {done,C,L,Reply}->{L,Reply} after 3000->erlang:error(done_timeout) end||C<-Clients],
    Events=[event()||_<-Clients],
    true=lists:sort(Replies)==lists:sort([{L,R}||{_,L,R,_,_,_}<-Events]),
    R1=request(P,lr,l,commit,a),R2=request(P,rr,r,commit,RR),
    [E1,E2]=[event(),event()],
    Ref=make_ref(),P!{snapshot,self(),Ref},
    {C0,A0,B0,Ledger}=receive {snapshot,Ref,C,A,B,L}->{C,A,B,L} after 3000->erlang:error(snapshot_timeout) end,
    io:format("CASE ~p ~p ~p ~p~n",[I,Relation,Capacity,Kind]),
    [io:format("EV ~p ~p ~p ~p ~p ~p~n",tuple_to_list(E))||E<-Events++[E1,E2]],
    io:format("END ~p ~p ~p ~p ~p ~p ~p~n",[C0,A0,B0,maps:get(l,Ledger),maps:get(r,Ledger),R1,R2]),
    P!stop.
main() ->
    [run(I,R,C,K)||I<-lists:seq(1,16),R<-[same,distinct],C<-[1,2],K<-[commit_only,race]],
    halt(0).
