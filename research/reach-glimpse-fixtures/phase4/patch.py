import pathlib
r=pathlib.Path("/tmp/analyzer/deps/reach")
f=r/"lib/reach/frontend/gleam.ex"
s=f.read_text()
def rep(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)
s=rep(s,'{:ok, {:module, _imports, _types, _aliases, _consts, functions}} ->','{:ok, {:module, imports, _types, _aliases, _consts, functions}} ->')
s=rep(s,'        counter = Keyword.get(opts, :counter, Counter.new())','''        counter = Keyword.get(opts, :counter, Counter.new())
        context = binding_context(imports, functions, file, opts, line_offsets)''')
s=rep(s,'translate_function(func, counter, file, line_offsets)','translate_function(func, counter, file, context)')
s=rep(s,'  defp span(offsets, {:span, start, end_byte}, file) do','''  defp span(%{lines: lines}, loc, file), do: span(lines, loc, file)
  defp span(offsets, {:span, start, end_byte}, file) do''')
s=rep(s,'    param_nodes =\n      params\n      |> Enum.map(&translate_param(&1, counter, file, offsets))','''    offsets = Map.put(offsets, :bound, bound_names(params))
    param_nodes =
      params
      |> Enum.map(&translate_param(&1, counter, file, offsets))''')
s=rep(s,'        publicity: publicity\n','        publicity: publicity,\n        gleam_module: offsets.module\n')
s=rep(s,'    {module, function} = extract_call_info(func_expr)','    {module, function, resolution} = extract_call_info(func_expr, offsets)')
s=rep(s,'        kind: if(module, do: :remote, else: :local)','        kind: if(module, do: :remote, else: :local),\n        gleam_resolution: resolution,\n        gleam_callee_span: elem(func_expr, 1),\n        gleam_callee_name: callee_name(func_expr)')
s=rep(s,'      type: :call,\n      meta: %{function: String.to_atom(label), kind: :field_access},','''      type: if(offsets.module, do: :access, else: :call),
      meta: if(offsets.module,
        do: %{field: String.to_atom(label), kind: :field_access,
              gleam_reference: extract_call_info({:field_access, loc, container, label}, offsets)},
        else: %{function: String.to_atom(label), kind: :field_access}),''')
# Thread binding environments through ordered statements and nested scopes.
s=rep(s,'    Enum.map(stmts, &translate_statement(&1, counter, file, offsets))','''    {nodes, _context} =
      Enum.map_reduce(stmts, offsets, fn stmt, context ->
        node = translate_statement(stmt, counter, file, context)
        bindings = case stmt do
          {:assignment, _, _, pattern, _, _} -> bound_names(pattern)
          {:use, _, patterns, _} -> bound_names(patterns)
          _ -> MapSet.new()
        end
        {node, Map.update!(context, :bound, &MapSet.union(&1, bindings))}
      end)
    nodes''')
s=rep(s,'    param_nodes =\n      Enum.map(params, fn {:fn_parameter, name_info, _type} ->','''    offsets = Map.update!(offsets, :bound, &MapSet.union(&1, bound_names(params)))
    param_nodes =
      Enum.map(params, fn {:fn_parameter, name_info, _type} ->''')
s=rep(s,'        guard_node =\n          case guard do','''        offsets = Map.update!(offsets, :bound, &MapSet.union(&1, bound_names(patterns)))
        guard_node =
          case guard do''')

a=s.index('  defp extract_call_info(')
b=s.index('  defp parse_int',a)
s=s[:a]+'''  # Explicit source root is required for stable Gleam module identity.
  def module_identity(file, opts) do
    case Keyword.get(opts, :gleam_source_root) do
      nil -> nil
      root ->
        rel = Path.relative_to(Path.expand(file), Path.expand(root))
        if Path.type(rel) == :relative and not String.starts_with?(rel, "../") and rel != "..",
          do: rel |> Path.rootname() |> String.to_atom(),
          else: nil
    end
  end

  defp binding_context(imports, functions, file, opts, lines) do
    {modules, values} =
      Enum.reduce(imports, {%{}, %{}}, fn
        {:definition, _, {:import, _, path, name, _, imported}}, {mods, vals} ->
          mod = String.to_atom(path)
          mods = case name do
            {:some, {:named, alias_name}} -> Map.put(mods, alias_name, mod)
            :none -> Map.put(mods, List.last(String.split(path, "/")), mod)
            _ -> mods
          end
          vals = Enum.reduce(imported, vals, fn
            {:unqualified_import, value, alias_name}, acc ->
              local = case alias_name do {:some, n} -> n; :none -> value end
              Map.put(acc, local, {mod, String.to_atom(value)})
          end)
          {mods, vals}
        _, acc -> acc
      end)
    defined = MapSet.new(for {:definition, _, {:function, _, name, _, _, _, _}} <- functions, do: name)
    %{lines: lines, module: module_identity(file, opts), modules: modules,
      values: values, defined: defined, bound: MapSet.new()}
  end

  # Conservative function-wide shadow guard. It deliberately abstains even
  # before a later shadowing binding or in disjoint lexical branches.
  defp bound_names(value), do: collect_bound(value, MapSet.new())
  defp collect_bound({:named, name}, acc) when is_binary(name), do: MapSet.put(acc, name)
  defp collect_bound({:pattern_variable, _, name}, acc), do: MapSet.put(acc, name)
  defp collect_bound({:pattern_assignment, _, pattern, name}, acc),
    do: collect_bound(pattern, MapSet.put(acc, name))
  defp collect_bound({:shorthand_field, name, _}, acc), do: MapSet.put(acc, name)
  defp collect_bound(value, acc) when is_tuple(value),
    do: collect_bound(Tuple.to_list(value), acc)
  defp collect_bound(value, acc) when is_list(value),
    do: Enum.reduce(value, acc, &collect_bound/2)
  defp collect_bound(_, acc), do: acc

  defp callee_name({:variable, _, name}), do: name
  defp callee_name({:field_access, _, {:variable, _, mod}, name}), do: mod <> "." <> name
  defp callee_name(_), do: nil

  defp extract_call_info({:field_access, _, {:variable, _, mod}, func}, %{module: nil}),
    do: {String.to_atom(mod), String.to_atom(func), :legacy}
  defp extract_call_info({:variable, _, name}, %{module: nil}),
    do: {nil, String.to_atom(name), :legacy}
  defp extract_call_info(_, %{module: nil}), do: {nil, :unknown, :legacy}

  defp extract_call_info({:field_access, _, {:variable, _, mod}, func}, ctx) do
    case {MapSet.member?(ctx.bound, mod), Map.get(ctx.modules, mod)} do
      {false, target} when not is_nil(target) -> {target, String.to_atom(func), :imported}
      _ -> {nil, :unknown, :unresolved}
    end
  end

  defp extract_call_info({:variable, _, name}, ctx) do
    cond do
      MapSet.member?(ctx.bound, name) -> {nil, :unknown, :indirect}
      MapSet.member?(ctx.defined, name) and not is_nil(ctx.module) ->
        {ctx.module, String.to_atom(name), :local}
      Map.has_key?(ctx.values, name) ->
        {mod, fun} = Map.fetch!(ctx.values, name)
        {mod, fun, :imported}
      true -> {nil, :unknown, :unresolved}
    end
  end
  defp extract_call_info(_, _), do: {nil, :unknown, :indirect}

'''+s[b:]
f.write_text(s)
f=r/"lib/reach/project.ex";s=f.read_text()
s=rep(s,'    module_name = module_from_path(path)','''    module_name =
      if Path.extname(path) == ".gleam" and Keyword.has_key?(opts, :gleam_source_root) do
        Reach.Frontend.Gleam.module_identity(path, opts)
      else
        module_from_path(path)
      end''')
f.write_text(s)
f=r/"lib/reach/call_graph.ex";s=f.read_text()
s=rep(s,'        call_node.type == :call,','        call_node.type == :call,\n        call_node.meta[:gleam_resolution] not in [:indirect, :unresolved],')
s=rep(s,'      caller_id = {nil, caller_def.meta[:name], caller_def.meta[:arity]}','      caller_id = {caller_def.meta[:gleam_module], caller_def.meta[:name], caller_def.meta[:arity]}')
f.write_text(s)
