# Independently collect native declarations + Reach edges, and emitted Erlang AST.
for p <- Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin"), do: :code.add_patha(to_charlist(p))
defmodule Extract do
  def norm({:span,_,_}), do: :span
  def norm(t) when is_tuple(t), do: t |> Tuple.to_list() |> Enum.map(&norm/1) |> List.to_tuple()
  def norm(l) when is_list(l), do: Enum.map(l,&norm/1)
  def norm(x), do: x
  def hash(t), do: :crypto.hash(:sha256,:erlang.term_to_binary(t,[:deterministic])) |> Base.encode16(case: :lower)
  def key(m,f,a), do: "#{m}:#{f}/#{a}"
  def native(root) do
    files=Path.wildcard(root<>"/**/*.gleam") |> Enum.sort()
    modules=Enum.map(files,fn f ->
      m=Path.relative_to(f,root)|>Path.rootname()
      {:ok,{:module,imports,types,aliases,constants,functions}}=:glance.module(File.read!(f))
      declarations=for {:definition,attrs,{:function,_,name,_,params,_,_}=body}<-functions do
        %{id: key(m,name,length(params)),hash: hash(norm({attrs,body}))}
      end
      {m,%{context: hash(norm({imports,types,aliases,constants})),functions: declarations}}
    end)|>Map.new()
    {us,p}=:timer.tc(fn -> Reach.Project.from_sources(files,gleam_source_root: root,retain_module_sdgs: true,parse_concurrency: 2,build_concurrency: 2) end)
    edges=Enum.map(Graph.edges(p.call_graph),fn e ->
      {m,f,a}=e.v1;{tm,tf,ta}=e.v2
      [key(m,f,a),key(tm,tf,ta)]
    end)
    %{modules: modules,edges: Enum.uniq(edges)|>Enum.sort(),build_us: us}
  end
  def walk({:call,_,{:atom,_,f},args},m),do: [{:named,key(m,f,length(args))}|walk(args,m)]
  def walk({:call,_,{:remote,_,{:atom,_,m2},{:atom,_,f}},args},m),do: [{:named,key(m2,f,length(args))}|walk(args,m)]
  def walk({:call,_,callee,args},m),do: [{:dynamic,inspect(:erl_parse.map_anno(fn _ -> 0 end,callee))}|walk(callee,m)++walk(args,m)]
  def walk({:fun,_,{:function,f,a}},m) when is_atom(f) and is_integer(a),do: [{:reference,key(m,f,a)}]
  def walk({:fun,_,{:function,{:atom,_,m},{:atom,_,f},{:integer,_,a}}},_),do: [{:reference,key(m,f,a)}]
  def walk(t,m) when is_tuple(t),do: walk(Tuple.to_list(t),m)
  def walk(l,m) when is_list(l),do: Enum.flat_map(l,&walk(&1,m))
  def walk(_,_),do: []
  def compiled(root) do
    modules=for f<-Path.wildcard(root<>"/**/*.erl") do
      {:ok,forms}=:epp.parse_file(to_charlist(f),[],[])
      true=Enum.all?(forms,&(not match?({:error,_},&1)))
      {:attribute,_,:module,m}=Enum.find(forms,&match?({:attribute,_,:module,_},&1))
      m=Atom.to_string(m)|>String.replace("@","/")
      functions=for {:function,_,name,a,clauses}=form<-forms do
        calls=Enum.map(walk(clauses,m),fn {kind,target}->[Atom.to_string(kind),String.replace(target,"@","/")] end)
        %{id: key(m,name,a),hash: hash(:erl_parse.map_anno(fn _ -> 0 end,form)),calls: calls}
      end
      context=for {:attribute,_,kind,_}=f<-forms,kind in [:type,:opaque,:compile,:behaviour],do: :erl_parse.map_anno(fn _ -> 0 end,f)
      {m,%{functions: functions,context: hash(context)}}
    end
    Map.new(modules)
  end
end
root=System.fetch_env!("FRONTIER_ROOT")
out=System.fetch_env!("RESULTS")
for path<-Path.wildcard(root<>"/*")|>Enum.sort(),File.dir?(path<>"/src") do
  name=Path.basename(path)
  # Compile gate required for actual executable-representation evidence.
  if File.exists?(path<>"/compiled.ok") do
    result=%{native: Extract.native(path<>"/src"),compiled: Extract.compiled(path<>"/emitted")}
    File.write!(Path.join(out,name<>".json"),Jason.encode!(result,pretty: true))
    IO.puts("EXTRACTED "<>name)
  end
end
