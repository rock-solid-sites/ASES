# Restricted compiler-emitted AST interpreter. Only concrete Boolean guards,
# known named function values, local forwarding and explicitly catalogued FFI.
# Unknown syntax is rejected, unknown external semantics remains opaque.
defmodule Extract do
  def load(path) do
    {:ok,forms}=:epp.parse_file(to_charlist(path),[],[])
    true=Enum.all?(forms,&(not match?({:error,_},&1)))
    Map.new(for {:function,_,f,a,c}<-forms,do: {{f,a},c})
  end
  def seq([e],env,defs,events),do: eval(e,env,defs,events)
  def seq([e|rest],env,defs,events) do
    {_,env,events}=eval(e,env,defs,events)
    seq(rest,env,defs,events)
  end
  def eval({:var,_,v},env,_,events),do: {Map.fetch!(env,v),env,events}
  def eval({:atom,_,b},env,_,events) when b in [true,false],do: {b,env,events}
  def eval({:fun,_,{:function,f,a}},env,_,events),do: {{:local,f,a},env,events}
  def eval({:fun,_,{:function,{:atom,_,m},{:atom,_,f},{:integer,_,a}}},env,_,events),do: {{:remote,m,f,a},env,events}
  def eval({:match,_,{:var,_,v},rhs},env,defs,events) do
    {r,env,events}=eval(rhs,env,defs,events)
    {r,Map.put(env,v,r),events}
  end
  def eval({:case,_,cond,clauses},env,defs,events) do
    {b,env,events}=eval(cond,env,defs,events)
    true=is_boolean(b)
    [{:clause,_,_,[],body}]=Enum.filter(clauses,fn
      {:clause,_,[{:atom,_,c}],[],_}-> b==c
      _->raise "unsupported case"
    end)
    {r,_,events}=seq(body,env,defs,events)
    {r,env,events}
  end
  def eval({:tuple,_,args},env,defs,events) do
    {values,env,events}=args(args,env,defs,events)
    {values,env,events}
  end
  def eval({:call,_,callee,arguments},env,defs,events) do
    {target,env,events}=case callee do
      {:atom,_,f}->{{:local,f,length(arguments)},env,events}
      {:remote,_,{:atom,_,m},{:atom,_,f}}->{{:remote,m,f,length(arguments)},env,events}
      _->eval(callee,env,defs,events)
    end
    {av,env,events}=args(arguments,env,defs,events)
    {r,events}=invoke(target,av,defs,events)
    {r,env,events}
  end
  def eval(e,_,_,_),do: raise "unsupported AST #{inspect(e)}"
  def args(args,env,defs,events) do
    Enum.reduce(args,{[],env,events},fn a,{vs,e,es}->
      {r,e,es}=eval(a,e,defs,es);{vs++[r],e,es}
    end)
  end
  def invoke({:remote,:fixture,f,a},args,defs,events),do: invoke({:local,f,a},args,defs,events)
  def invoke({:local,f,a},args,defs,events) do
    [{:clause,_,params,[],body}]=Map.fetch!(defs,{f,a})
    env=Map.new(Enum.zip(params,args),fn {{:var,_,v},arg}->{v,arg} end)
    {r,_,es}=seq(body,env,defs,events);{r,es}
  end
  def invoke({:remote,:effects_ffi,f,a},args,_defs,events) do
    true=length(args)==a
    true=f in [:put_a,:put_b,:take_a,:take_b,:fail_b,:mystery]
    id=length(events)
    {id,events++[%{op: Atom.to_string(f),args: args,id: id}]}
  end
end
defs=Extract.load(System.fetch_env!("EMITTED"))
rows=for f<-[:correlated,:independent,:same,:partial,:unknown],b<-[true,false],c<-[true,false],rev<-[true,false] do
  {result,events}=Extract.invoke({:local,f,4},[b,c,"x",rev],defs,[])
  # This is an effect plan, not an execution trace: after a failing event the
  # later planned operation is not necessarily executed.
  %{name: Atom.to_string(f),b: b,c: c,reverse: rev,events: events,result: result}
end
File.write!(Path.join(System.fetch_env!("RESULTS"),"plans.json"),:json.encode(rows))
