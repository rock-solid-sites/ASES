for p <- Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin"), do: :code.add_patha(to_charlist(p))
root = System.fetch_env!("FIXTURE_ROOT")
out = System.fetch_env!("RESULTS")
files = Path.wildcard(root <> "/**/*.gleam") |> Enum.sort()
project = Reach.Project.from_sources(files, gleam_source_root: root, retain_module_sdgs: true, parse_concurrency: 2, build_concurrency: 2)
edges = Graph.edges(project.call_graph)
# Use call graph labels for direct edges; retain unresolved IR sites separately.
by_id = Enum.group_by(edges, fn e -> {:call, id} = e.label; id end)
idstr = fn {m,f,a} -> %{module: Atom.to_string(m), function: Atom.to_string(f), arity: a} end
rows = for n <- Map.values(project.nodes), n.type == :call,
  n.meta[:gleam_resolution] != nil do
  {:span, a, b} = n.meta[:gleam_callee_span]
  file = Path.relative_to(n.source_span.file,root)
  targets = Enum.map(Map.get(by_id,n.id,[]), fn e -> %{caller: idstr.(e.v1), callee: idstr.(e.v2)} end)
  %{file: file,start: a,end: b,token: n.meta[:gleam_callee_name],resolution: n.meta[:gleam_resolution],arity: n.meta[:arity],targets: targets,node_id: n.id}
end
rows = Enum.sort_by(rows,&{&1.file,&1.start,&1.end})
inventory = Path.wildcard(root <> "/**/*")
  |> Enum.filter(&File.regular?/1)
  |> Map.new(fn file ->
    {Path.relative_to(file,root), :crypto.hash(:sha256,File.read!(file)) |> Base.encode16(case: :lower)}
  end)
File.write!(Path.join(out,"reach-sites.json"),Jason.encode!(%{modules: length(files),edge_count: length(edges),sites: rows,source_inventory: inventory},pretty: true))
IO.inspect(%{modules: length(files),edge_count: length(edges),sites: length(rows)})

