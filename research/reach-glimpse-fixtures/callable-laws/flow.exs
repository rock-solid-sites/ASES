# Bounded abstract interpreter over independently compiler-resolved Erlang AST.
# Track callable values, lexical environments, case joins, function returns and
# argument forwarding. Unsupported/recursive computation remains unknown.
defmodule Flow do
  def load(path) do
    {:ok,forms}=:epp.parse_file(to_charlist(path),[],[])
    true=Enum.all?(forms,&(not match?({:error,_},&1)))
    Map.new(for {:function,_,f,a,c}<-forms,do: {{f,a},c})
  end
  def seq([],env,_,_,events),do: {[:unknown],env,events}
  def seq([e],env,defs,depth,events),do: eval(e,env,defs,depth,events)
  def seq([e|rest],env,defs,depth,events) do
    {_,env,events}=eval(e,env,defs,depth,events)
    seq(rest,env,defs,depth,events)
  end
  def eval({:var,_,v},env,_,_,events),do: {Map.get(env,v,[:unknown]),env,events}
  def eval({:fun,_,{:function,f,a}},env,_,_,events),do: {[{:named,f,a}],env,events}
  def eval({:fun,_,{:function,{:atom,_,:fixture},{:atom,_,f},{:integer,_,a}}},env,_,_,events),do: {[{:named,f,a}],env,events}
  def eval({:fun,loc,{:clauses,clauses}},env,_,_,events),do: {[{:closure,loc,clauses,env}],env,events}
  def eval({:match,_,{:var,_,v},rhs},env,defs,depth,events) do
    {r,env,events}=eval(rhs,env,defs,depth,events)
    {r,Map.put(env,v,r),events}
  end
  def eval({:case,_,cond,clauses},env,defs,depth,events) do
    {_,env,events}=eval(cond,env,defs,depth,events)
    {values,events}=Enum.reduce(clauses,{[],events},fn
      {:clause,_,[{:atom,_,b}],[],body},{vs,es} when b in [true,false] ->
        {r,_,es}=seq(body,env,defs,depth,es);{vs++r,es}
      _,{vs,es}->{[:unknown|vs],[%{kind: "unsupported_case"}|es]}
    end)
    {Enum.uniq(values),env,events}
  end
  def eval({:call,loc,callee,args},env,defs,depth,events) do
    {targets,env,events}=case callee do
      {:atom,_,f}->{[{:named,f,length(args)}],env,events}
      {:remote,_,{:atom,_,:fixture},{:atom,_,f}}->{[{:named,f,length(args)}],env,events}
      _->eval(callee,env,defs,depth,events)
    end
    {av,env,events}=Enum.reduce(args,{[],env,events},fn a,{vs,e,es}->
      {r,e,es}=eval(a,e,defs,depth,es);{vs++[r],e,es}
    end)
    names=Enum.map(targets,fn
      {:named,f,a}->"#{f}/#{a}"
      {:closure,l,_,_}->"closure@#{inspect(l)}"
      :unknown->"unknown"
      _->"unknown"
    end)|>Enum.uniq()|>Enum.sort()
    dynamic=not match?({:atom,_,_},callee) and not match?({:remote,_,_,_},callee)
    events=[%{kind: if(dynamic,do: "dynamic_call",else: "named_call"),location: inspect(loc),targets: names}|events]
    {results,events}=Enum.reduce(targets,{[],events},fn t,{rs,es}->
      {r,es}=invoke(t,av,defs,depth+1,es);{rs++r,es}
    end)
    {Enum.uniq(results),env,events}
  end
  def eval({:op,_,_,a,b},env,defs,depth,events) do
    {_,env,events}=eval(a,env,defs,depth,events)
    {_,env,events}=eval(b,env,defs,depth,events)
    {[:scalar],env,events}
  end
  def eval({k,_,_},env,_,_,events) when k in [:integer,:atom,:float,:string],do: {[:scalar],env,events}
  def eval(e,env,_,_,events),do: {[:unknown],env,[%{kind: "unsupported_expression",form: inspect(e,limit: 3)}|events]}
  def invoke(_,_,_,depth,events) when depth>12,do: {[:unknown],[%{kind: "depth_limit"}|events]}
  def invoke({:named,f,a},args,defs,depth,events),do: body(Map.get(defs,{f,a}),args,%{},defs,depth,events)
  def invoke({:closure,_,clauses,captured},args,defs,depth,events),do: body(clauses,args,captured,defs,depth,events)
  def invoke(_,_,_,_,events),do: {[:unknown],events}
  def body([{:clause,_,params,[],body}],args,env,defs,depth,events) when length(params)==length(args) do
    if Enum.all?(params,&match?({:var,_,_},&1)) do
      env=Enum.zip(params,args)|>Enum.reduce(env,fn {{:var,_,v},a},e->Map.put(e,v,a) end)
      {r,_,es}=seq(body,env,defs,depth,events);{r,es}
    else
      {[:unknown],[%{kind: "unsupported_parameters"}|events]}
    end
  end
  def body(_,_,_,_,_,events),do: {[:unknown],[%{kind: "unsupported_body"}|events]}
end
defs=Flow.load(System.fetch_env!("EMITTED"))
roots=[branch_two: 2,branch_same: 2,shadow: 1,capture: 2,unknown: 2,branch_unknown: 3,forward: 2,returned: 2]
rows=Map.new(roots,fn {f,a}->
  {_,events}=Flow.invoke({:named,f,a},List.duplicate([:unknown],a),defs,0,[])
  events=Enum.reverse(events)
  true=Enum.all?(events,&(&1.kind in ["dynamic_call","named_call"]))
  dynamic=Enum.filter(events,&(&1.kind=="dynamic_call"))
  {Atom.to_string(f),%{events: events,dynamic: dynamic}}
end)
File.write!(Path.join(System.fetch_env!("RESULTS"),"flow.json"),Jason.encode!(rows,pretty: true))
