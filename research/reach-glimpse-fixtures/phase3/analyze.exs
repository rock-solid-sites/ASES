for p <- Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin"), do: :code.add_patha(to_charlist(p))
root = System.fetch_env!("FIXTURE_ROOT")
out = System.fetch_env!("RESULTS")
files = Path.wildcard(root <> "/*.gleam") |> Enum.sort()
p = Reach.Project.from_sources(files, gleam_source_root: root, retain_module_sdgs: true, parse_concurrency: 2, build_concurrency: 2)
edges = Graph.edges(p.call_graph)
actual = MapSet.new(Enum.map(edges, &{&1.v1, &1.v2}))
expected = [
  {{:fixture,:aliased,1},{:left,:value,1}},
  {{:fixture,:unqualified,1},{:right,:value,1}},
  {{:fixture,:closure,1},{:left,:value,1}},
  {{:fixture,:original,1},{:fixture,:indirect,2}},
  {{:fixture,:effect_a,1},{:ffi,:put,1}},
  {{:fixture,:effect_b,0},{:ffi,:get,0}}
]
nodes = Map.values(p.nodes)
unknown = Enum.filter(nodes, &(&1.type == :call and &1.meta[:gleam_resolution] in [:indirect,:unresolved]))
legacy = Reach.Project.from_sources(files, retain_module_sdgs: false, parse_concurrency: 2, build_concurrency: 2)
legacy_edges = MapSet.new(Enum.map(Graph.edges(legacy.call_graph), &{&1.v1, &1.v2}))
controls = [
  {"legacy call edges retained", length(Graph.edges(legacy.call_graph)) == 18 and MapSet.member?(legacy_edges, {{nil,:aliased,1},{:l,:value,1}})},
  {"indirect callee names retained", MapSet.subset?(MapSet.new(["f","other_value"]), MapSet.new(Enum.map(unknown,& &1.meta[:gleam_callee_name])))},
  {"six direct edges", Enum.all?(expected, &MapSet.member?(actual,&1))},
  {"no nil caller", Enum.all?(edges, &(elem(&1.v1,0) != nil))},
  {"no fake indirect/shadow direct edges", Enum.all?(edges, &(elem(&1.v1,1) not in [:shadow,:indirect]))},
  {"no reference-as-call", Enum.all?(edges, &(&1.v2 != {nil,:value,0} and &1.v2 != {:left,:value,0}))},
  {"explicit indirect sites", Enum.count(unknown, &(&1.meta[:gleam_resolution] == :indirect)) >= 2},
  {"distinct same-name modules", Map.has_key?(p.modules,:left) and Map.has_key?(p.modules,:right)}
]
File.write!(Path.join(out,"reach-patched-calls.txt"),inspect(edges,limit: :infinity,pretty: true))
File.write!(Path.join(out,"reach-unresolved.txt"),inspect(unknown,limit: :infinity,pretty: true))
File.write!(Path.join(out,"reach-controls.txt"),inspect(controls,limit: :infinity,pretty: true))
IO.inspect(controls)
unless Enum.all?(controls,fn {_,ok} -> ok end), do: raise("Reach controls failed")
