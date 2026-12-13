for p <- Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin"), do: :code.add_patha(to_charlist(p))
root = System.fetch_env!("FIXTURE_ROOT")
out = System.fetch_env!("RESULTS")
defmodule Facts do
  def walk({:call, loc, callee, args}, owner) do
    [%{owner: owner, span: inspect(loc), callee: inspect(callee), args: Enum.map(args,&inspect/1)}] ++ walk(args,owner)
  end
  def walk(t,owner) when is_tuple(t), do: walk(Tuple.to_list(t),owner)
  def walk(l,owner) when is_list(l), do: Enum.flat_map(l,&walk(&1,owner))
  def walk(_, _), do: []
  def erl_walk({:op,line,:!,dest,msg}, owner), do: [%{kind: "send", owner: owner, line: inspect(line), destination: inspect(dest), message: inspect(msg)}] ++ erl_walk([dest,msg],owner)
  def erl_walk({:receive,line,clauses},owner), do: [%{kind: "receive",owner: owner,line: inspect(line), clauses: inspect(clauses,limit: :infinity)}] ++ erl_walk(clauses,owner)
  def erl_walk({:receive,line,clauses,timeout,body},owner), do: [%{kind: "receive",owner: owner,line: inspect(line),clauses: inspect(clauses,limit: :infinity),timeout: inspect(timeout)}] ++ erl_walk([clauses,body],owner)
  def erl_walk({:call,line,{:atom,_,:spawn},args},owner), do: [%{kind: "spawn",owner: owner,line: inspect(line),args: inspect(args)}] ++ erl_walk(args,owner)
  def erl_walk(t,owner) when is_tuple(t), do: erl_walk(Tuple.to_list(t),owner)
  def erl_walk(l,owner) when is_list(l), do: Enum.flat_map(l,&erl_walk(&1,owner))
  def erl_walk(_, _), do: []
end
{:ok, {:module, imports, _, _, _, defs}} = :glance.module(File.read!(root<>"/flow_cases.gleam"))
aliases = Map.new(for {:definition,_,{:import,_,mod,{:some,{:named,local}},_,_}} <- imports, do: {local,mod})
# Extract argument-flow facts for a syntactically established simple forwarding function.
# Public callers beyond the fixture remain unknown. No exhaustive points-to claim.
[{:definition,_,{:function,_, "invoke", :public, params, _, [{:expression,{:call,_,{:variable,_,parameter},_}}]}}] = Enum.filter(defs,fn {:definition,_,{:function,_,n,_,_,_,_}}->n=="invoke" end)
index = Enum.find_index(params,fn {:function_parameter,_,{:named,n},_}-> n==parameter; _->false end)
true = is_integer(index)
rows = Enum.flat_map(defs,fn {:definition,_,{:function,_,name,_,_,_,body}} ->
  # Preserve entire native call-site AST, only classify direct local invoke calls.
  for {:expression,{:call,loc,{:variable,_,"invoke"},args}} <- body do
    {:unlabelled_field,arg}=Enum.at(args,index)
    candidate = case arg do
      {:field_access,_,{:variable,_,alias_name},fun} -> %{kind: "named_function_candidate", module: Map.get(aliases,alias_name), name: fun}
      {:fn,{:span,a,b},_,_,_} -> %{kind: "closure_candidate", start: a,end: b}
      {:variable,_,name} -> %{kind: "unknown_parameter", name: name}
      _ -> %{kind: "unknown_expression"}
    end
    %{caller: name, call_span: inspect(loc), parameter: parameter, parameter_index: index, candidate: candidate}
  end
end)
# Extraction of target-specific foreign function boundaries.
{:ok, {:module, _, _, _, _, foreign}} = :glance.module(File.read!(root<>"/actor_cross.gleam"))
bindings = for {:definition,attrs,{:function,_,name,_,params,_,_}} <- foreign,
  {:attribute,"external",[{:variable,_,"erlang"},{:string,_,mod},{:string,_,fun}]} <- attrs do
  %{gleam: "actor_cross:"<>name<>"/"<>Integer.to_string(length(params)), target: "erlang", native_module: mod, native_function: fun, arity: length(params)}
end
{:ok,forms} = :epp.parse_file(to_charlist(root<>"/cross_ffi.erl"),[],[])
native = Enum.flat_map(forms,fn
 {:function,_,name,arity,clauses} -> Facts.erl_walk(clauses,Atom.to_string(name)<>"/"<>Integer.to_string(arity))
 _ -> []
end)
controls = [
 {"named argument candidate", Enum.any?(rows,&(&1.caller=="named" and &1.candidate==%{kind: "named_function_candidate",module: "left",name: "value"}))},
 {"closure argument candidate", Enum.any?(rows,&(&1.caller=="anonymous" and &1.candidate.kind=="closure_candidate"))},
 {"open parameter remains unknown", Enum.any?(rows,&(&1.caller=="dynamic" and &1.candidate.kind=="unknown_parameter"))},
 {"four target-specific FFI mappings", length(bindings)==4},
 {"native spawn", Enum.any?(native,&(&1.kind=="spawn" and &1.owner=="start/0"))},
 {"producer native send", Enum.any?(native,&(&1.kind=="send" and &1.owner=="send_value/2"))},
 {"consumer native request/receive", Enum.any?(native,&(&1.kind=="send" and &1.owner=="read_value/1")) and Enum.any?(native,&(&1.kind=="receive" and &1.owner=="read_value/1"))},
 {"actor loop receives and replies", Enum.any?(native,&(&1.kind=="receive" and &1.owner=="loop/1")) and Enum.any?(native,&(&1.kind=="send" and &1.owner=="loop/1"))}
]
File.write!(Path.join(out,"flow-and-effects.json"),Jason.encode!(%{flows: rows, foreign_bindings: bindings, native_operations: native, controls: Map.new(controls), limitations: ["simple direct forwarding function only","public caller universe not closed","operation sites are not proven communication edges"]},pretty: true))
IO.inspect(controls)
unless Enum.all?(controls,fn {_,ok}->ok end), do: raise("Flow/effect control failed")
