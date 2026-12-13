# Independent BEAM parser over actual compiler output. Direct named calls and dynamic sites.
defmodule Oracle do
  def walk({:call,_,{:atom,_,f},args},m), do: [{:direct,m,f,length(args)}|walk(args,m)]
  def walk({:call,_,{:remote,_,{:atom,_,m2},{:atom,_,f}},args},m), do: [{:direct,m2,f,length(args)}|walk(args,m)]
  def walk({:call,_,callee,args},m), do: [{:dynamic,inspect(callee)}|walk(callee,m)++walk(args,m)]
  def walk(t,m) when is_tuple(t),do: walk(Tuple.to_list(t),m)
  def walk(l,m) when is_list(l),do: Enum.flat_map(l,&walk(&1,m))
  def walk(_, _),do: []
end
root=System.fetch_env!("GENERATED")
out=System.fetch_env!("RESULTS")
rows=for path<-Path.wildcard(root<>"/*.erl"),reduce: [] do
  acc ->
    {:ok,forms}=:epp.parse_file(to_charlist(path),[],[])
    {:attribute,_,:module,m}=Enum.find(forms,&match?({:attribute,_,:module,_},&1))
    true=Enum.all?(forms, &(not match?({:error,_},&1)))
    acc++for {:function,_,f,a,clauses}<-forms do
      %{module: to_string(m),function: to_string(f),arity: a,file: Path.basename(path),calls: Enum.map(Oracle.walk(clauses,m),fn
        {:direct,tm,tf,ta}->%{kind: "direct",module: to_string(tm),function: to_string(tf),arity: ta}
        {:dynamic,expr}->%{kind: "dynamic",expression: expr}
      end)}
    end
end
File.write!(Path.join(out,"oracle.json"),Jason.encode!(rows,pretty: true))
IO.inspect(%{functions: length(rows)})
