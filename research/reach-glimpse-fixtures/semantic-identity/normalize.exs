# Narrow, explicit normalization. No general beta-reduction or arbitrary alias substitution.
for p <- Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin"), do: :code.add_patha(to_charlist(p))
defmodule Canon do
  def norm({:span,_,_}), do: :span
  def norm(t) when is_tuple(t), do: t |> Tuple.to_list() |> Enum.map(&norm/1) |> List.to_tuple()
  def norm(l) when is_list(l), do: Enum.map(l,&norm/1)
  def norm(x), do: x
  def hash(t), do: :crypto.hash(:sha256,:erlang.term_to_binary(t,[:deterministic])) |> Base.encode16(case: :lower)
  def key(m,f,a), do: "#{m}:#{f}/#{a}"
  def alias_map(imports) do
    Map.new(imports,fn {:definition,_,{:import,_,m,alias_name,_,_}} ->
      a=case alias_name do
        {:some,{:named,n}} -> n
        :none -> List.last(String.split(m,"/"))
        other -> raise "Unsupported alias #{inspect(other)}"
      end
      {a,m}
    end)
  end
  def bound({:named,n}),do: [n]
  def bound({:pattern_variable,_,n}),do: [n]
  def bound(t) when is_tuple(t),do: bound(Tuple.to_list(t))
  def bound(l) when is_list(l),do: Enum.flat_map(l,&bound/1)
  def bound(_),do: []
  def contains?(term,name) when is_tuple(term),do: contains?(Tuple.to_list(term),name)
  def contains?(term,name) when is_list(term),do: Enum.any?(term,&contains?(&1,name))
  def contains?(term,name),do: term==name
  def alpha({:variable_type,loc,n},mapping),do: {:variable_type,loc,Map.get(mapping,n,n)}
  def alpha(t,m) when is_tuple(t),do: t |> Tuple.to_list() |> Enum.map(&alpha(&1,m)) |> List.to_tuple()
  def alpha(l,m) when is_list(l),do: Enum.map(l,&alpha(&1,m))
  def alpha(x,_),do: x
  def custom({:definition,attrs,{:custom_type,loc,n,pub,opaque,params,variants}}) do
    vars=Enum.map(Enum.with_index(params),fn {_,i}->"$t#{i}" end)
    {:definition,attrs,{:custom_type,loc,n,pub,opaque,vars,alpha(variants,Map.new(Enum.zip(params,vars)))}}
  end
  def custom(x),do: x
  def imports_norm(imports),do: Enum.map(imports,fn {:definition,attrs,{:import,loc,m,_,ts,vs}} -> {:definition,attrs,{:import,loc,m,:canonical_alias,ts,vs}} end)
  # Only reduce a linear chain of fresh local aliases, consumed once by final call.
  def native_chain([{:expression,{:call,l,{:variable,_,v},args}}],env,used) do
    case Map.fetch(env,v) do
      {:ok,ref} -> if Enum.all?(used,fn n->not contains?(args,n) end) and List.last(used)==v,
        do: {:ok,[{:expression,{:call,l,ref,args}}],used}, else: :no
      :error -> :no
    end
  end
  def native_chain([{:assignment,_,:let,{:pattern_variable,_,v},:none,rhs}|rest],env,used) do
    ref=case rhs do
      {:field_access,_,{:variable,_,_},_}=r when used==[] -> r
      {:variable,_,n} -> if List.last(used)==n,do: Map.get(env,n),else: nil
      _ -> nil
    end
    if ref && not Map.has_key?(env,v) && not contains?(ref,v),
      do: native_chain(rest,Map.put(env,v,ref),used++[v]),else: :no
  end
  def native_chain(_,_,_),do: :no
  def qualify({:field_access,l,{:variable,_,a},f},aliases,blocked) do
    if Map.has_key?(aliases,a) and a not in blocked,do: {:resolved_field,l,aliases[a],f},else: {:field_access,l,{:variable,:span,a},f}
  end
  def qualify(t,a,b) when is_tuple(t),do: t |> Tuple.to_list() |> Enum.map(&qualify(&1,a,b)) |> List.to_tuple()
  def qualify(l,a,b) when is_list(l),do: Enum.map(l,&qualify(&1,a,b))
  def qualify(x,_,_),do: x
  def native(root) do
    files=Path.wildcard(root<>"/**/*.gleam")|>Enum.sort()
    modules=Map.new(files,fn file ->
      m=Path.relative_to(file,root)|>Path.rootname()
      {:ok,ast}=:glance.module(File.read!(file))
      {:module,imports,types,aliases,constants,functions}=norm(ast)
      amap=alias_map(imports)
      fs=for {:definition,attrs,{:function,loc,n,pub,params,ret,body}=fn_ast}<-functions do
        # In this experiment only the two known root functions are eligible for
        # local value-flow normalization; other functions retain exact AST structure.
        eligible=m=="probe" and n in ["baseline","fused"]
        {newbody,flow}=if eligible do
          case native_chain(body,%{},[]) do
            {:ok,nb,chain} ->
              if Enum.any?(chain,&(&1 in bound(params))) or Enum.any?(Map.keys(amap),&(&1 in bound(params))),
                do: {body,[]},else: {nb,chain}
            _ -> {body,[]}
          end
        else
          {body,[]}
        end
        blocked=bound(params)++bound(newbody)
        canonical=if eligible,do: qualify({:function,loc,n,pub,params,ret,newbody},amap,blocked),else: fn_ast
        # Canonical alias is valid only for resolved field usages in these roots.
        # Other reached functions retain syntax (safe conservative invalidation).
        flow_target=case {flow,canonical} do
          {[_|_],{:function,_,_,_,_,_,[{:expression,{:call,_,{:resolved_field,_,tm,tf},args}}]}} -> key(tm,tf,length(args))
          _ -> nil
        end
        %{id: key(m,n,length(params)),hash: hash({attrs,canonical}),flow: flow,flow_target: flow_target,body: inspect(canonical,limit: :infinity)}
      end
      {m,%{context: hash({imports_norm(imports),Enum.map(types,&custom/1),aliases,constants}),functions: fs}}
    end)
    {us,p}=:timer.tc(fn -> Reach.Project.from_sources(files,gleam_source_root: root,retain_module_sdgs: true,parse_concurrency: 2,build_concurrency: 2) end)
    edges=Enum.map(Graph.edges(p.call_graph),fn e ->
      {m,f,a}=e.v1;{tm,tf,ta}=e.v2;[key(m,f,a),key(tm,tf,ta)]
    end)|>Enum.uniq()|>Enum.sort()
    flow=for {_m,d}<-modules,f<-d.functions,f.flow_target != nil,do: [f.id,f.flow_target]
    %{modules: modules,reach_edges: edges,flow_candidates: flow,build_us: us}
  end
  # OTP emitted expression forms, after removing source annotations.
  def ref({:fun,0,{:function,{:atom,0,m},{:atom,0,f},{:integer,0,a}}}),do: {m,f,a}
  def ref(_),do: nil
  def compiled_chain([{:call,0,{:var,0,v},args}],env,used) do
    case Map.fetch(env,v) do
      {:ok,{m,f,a}} -> if length(args)==a and List.last(used)==v and Enum.all?(used,fn n->not contains?(args,n) end),
        do: {:ok,[{:call,0,{:remote,0,{:atom,0,m},{:atom,0,f}},args}],used},else: :no
      _ -> :no
    end
  end
  def compiled_chain([{:match,0,{:var,0,v},rhs}|rest],env,used) do
    r=case rhs do
      {:var,0,n} -> if List.last(used)==n,do: Map.get(env,n),else: nil
      _ -> if used==[],do: ref(rhs),else: nil
    end
    if r && not Map.has_key?(env,v),do: compiled_chain(rest,Map.put(env,v,r),used++[v]),else: :no
  end
  def compiled_chain(_,_,_),do: :no
  def walk({:call,_,{:atom,_,f},args},m),do: [{:named,key(m,f,length(args))}|walk(args,m)]
  def walk({:call,_,{:remote,_,{:atom,_,m2},{:atom,_,f}},args},m),do: [{:named,key(m2,f,length(args))}|walk(args,m)]
  def walk({:call,_,callee,args},m),do: [{:dynamic,inspect(callee)}|walk(callee,m)++walk(args,m)]
  def walk({:fun,_,{:function,f,a}},m) when is_atom(f) and is_integer(a),do: [{:reference,key(m,f,a)}]
  def walk({:fun,_,{:function,{:atom,_,m},{:atom,_,f},{:integer,_,a}}},_),do: [{:reference,key(m,f,a)}]
  def walk(t,m) when is_tuple(t),do: walk(Tuple.to_list(t),m)
  def walk(l,m) when is_list(l),do: Enum.flat_map(l,&walk(&1,m))
  def walk(_,_),do: []
  def erl_alpha({:var,l,n},mapping),do: {:var,l,Map.get(mapping,n,n)}
  def erl_alpha(t,m) when is_tuple(t),do: t |> Tuple.to_list() |> Enum.map(&erl_alpha(&1,m)) |> List.to_tuple()
  def erl_alpha(l,m) when is_list(l),do: Enum.map(l,&erl_alpha(&1,m))
  def erl_alpha(x,_),do: x
  def type_norm({:attribute,l,k,{n,body,vars}}) when k in [:type,:opaque] do
    map=Map.new(Enum.with_index(vars),fn {{:var,_,v},i}->{v,"$t#{i}"} end)
    {:attribute,l,k,{n,erl_alpha(body,map),erl_alpha(vars,map)}}
  end
  def type_norm(x),do: x
  def compiled(root) do
    Map.new(Path.wildcard(root<>"/**/*.erl"),fn file ->
      {:ok,forms}=:epp.parse_file(to_charlist(file),[],[])
      true=Enum.all?(forms,&(not match?({:error,_},&1)))
      {:attribute,_,:module,m}=Enum.find(forms,&match?({:attribute,_,:module,_},&1))
      m=Atom.to_string(m)|>String.replace("@","/")
      forms=Enum.map(forms,&:erl_parse.map_anno(fn _->0 end,&1))
      fs=for {:function,0,n,a,clauses}=f<-forms do
        {canon,flow}=case {m,n,clauses} do
          {"probe",root,[{:clause,0,params,[],body}]} when root in [:baseline,:fused] ->
            case compiled_chain(body,%{},[]) do
              {:ok,b,chain} ->
                if Enum.any?(chain,&contains?(params,&1)),do: {f,[]},else: {{:function,0,n,a,[{:clause,0,params,[],b}]},chain}
              _ -> {f,[]}
            end
          _ -> {f,[]}
        end
        calls=Enum.map(walk(canon,m),fn {k,t}->[Atom.to_string(k),String.replace(t,"@","/")] end)
        %{id: key(m,n,a),hash: hash(canon),calls: calls,flow: flow,body: inspect(canon,limit: :infinity)}
      end
      ctx=for {:attribute,_,kind,_}=f<-forms,kind in [:type,:opaque,:compile,:behaviour],do: type_norm(f)
      {m,%{functions: fs,context: hash(ctx)}}
    end)
  end
end
root=System.fetch_env!("FRONTIER_ROOT");out=System.fetch_env!("RESULTS")
for path<-Path.wildcard(root<>"/*")|>Enum.sort(),File.exists?(path<>"/compiled.ok") do
  name=Path.basename(path)
  result=%{native: Canon.native(path<>"/src"),compiled: Canon.compiled(path<>"/emitted")}
  File.write!(Path.join(out,name<>".json"),Jason.encode!(result,pretty: true))
  IO.puts("NORMALIZED "<>name)
end
