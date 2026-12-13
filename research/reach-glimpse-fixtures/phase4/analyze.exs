for p <- Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin"), do: :code.add_patha(to_charlist(p))
root = System.fetch_env!("FIXTURE_ROOT")
out = System.fetch_env!("RESULTS")
files = Path.wildcard(root <> "/**/*.gleam") |> Enum.sort()
p = Reach.Project.from_sources(files, gleam_source_root: root, retain_module_sdgs: true, parse_concurrency: 2, build_concurrency: 2)
edges = Graph.edges(p.call_graph)
actual = MapSet.new(Enum.map(edges, &{&1.v1, &1.v2}))
direct = fn name, mod, fun -> MapSet.member?(actual,{{:scope_cases,name,1},{mod,fun,1}}) end
nodes = Map.values(p.nodes)
unknown = Enum.filter(nodes, &(&1.type == :call and &1.meta[:gleam_resolution] in [:indirect,:unresolved]))
controls = [
 {"before later shadow resolved", direct.(:later_shadow,:right,:value)},
 {"outer call after lambda resolved", direct.(:nested_shadow,:right,:value)},
 {"disjoint branch resolved", direct.(:branches,:right,:value)},
 {"unicode direct call resolved", direct.(:unicode,:left,:value)},
 {"record field not module call", not MapSet.member?(actual,{{:scope_cases,:record_call,2},{:left,:value,1}})},
 {"no nil caller", Enum.all?(edges, &(elem(&1.v1,0) != nil))},
 {"three scope functions each have only one direct imported edge", Enum.all?([:later_shadow,:nested_shadow,:branches],fn n -> Enum.count(edges,&(&1.v1=={:scope_cases,n,1} and &1.v2=={:right,:value,1}))==1 end)}
]
File.write!(Path.join(out,"reach-scope-controls.txt"),inspect(controls,limit: :infinity,pretty: true))
File.write!(Path.join(out,"reach-scope-calls.txt"),inspect(edges,limit: :infinity,pretty: true))
File.write!(Path.join(out,"reach-scope-unresolved.txt"),inspect(unknown,limit: :infinity,pretty: true))
# Enumerate expression references, call targets and complex callee sites from native AST.
defmodule RefSites do
  def walk({:call, _, callee, args}, file, owner) do
    site(callee,file,owner,"call_target") ++ walk(args,file,owner) ++
      (if is_tuple(callee) and elem(callee,0) not in [:variable,:field_access], do: walk(callee,file,owner), else: [])
  end
  def walk({:function, _, name, _, _, _, body}, file, _owner), do: walk(body,file,name)
  def walk({:variable, _, _}=v,file,owner), do: site(v,file,owner,"reference")
  def walk({:field_access, _, base, _}=v,file,owner), do: site(v,file,owner,"reference") ++ walk(base,file,owner)
  def walk(t,file,owner) when is_tuple(t), do: walk(Tuple.to_list(t),file,owner)
  def walk(l,file,owner) when is_list(l), do: Enum.flat_map(l,&walk(&1,file,owner))
  def walk(_,_,_), do: []
  def site({:variable, {:span,a,b},name},file,owner,kind), do: [%{file: file, owner: owner, kind: kind, form: "variable", start: a, end: b, token: name}]
  def site({:field_access, {:span,a,b},_,name},file,owner,kind), do: [%{file: file, owner: owner, kind: kind, form: "field_access", start: a, end: b, token: name}]
  def site(other,file,owner,kind), do: [%{file: file, owner: owner, kind: kind, form: "complex", raw: inspect(other,limit: 5)}]
end
rows = Enum.flat_map(files, fn file ->
 {:ok, ast} = :glance.module(File.read!(file))
 RefSites.walk(ast, Path.relative_to(file, root), nil)
end) |> Enum.uniq()
File.write!(Path.join(out,"reference-sites.json"),Jason.encode!(rows,pretty: true))
IO.inspect(%{modules: length(files), sites: length(rows), controls: controls})
unless Enum.all?(controls,fn {_,ok}->ok end), do: raise("Scope controls failed")

