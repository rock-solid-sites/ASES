# Reach opt-in native Gleam frontend, actual package scope.
for p <- Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin"), do: :code.add_patha(to_charlist(p))
root=System.fetch_env!("FIXTURE_ROOT")
out=System.fetch_env!("RESULTS")
files=Path.wildcard(root<>"/**/*.gleam") |> Enum.sort()
{us,p}=:timer.tc(fn -> Reach.Project.from_sources(files,gleam_source_root: root,retain_module_sdgs: true,parse_concurrency: 2,build_concurrency: 2) end)
id=fn {m,f,a}-> %{module: to_string(m),function: to_string(f),arity: a} end
edges=Enum.map(Graph.edges(p.call_graph),fn e->%{from: id.(e.v1),to: id.(e.v2)} end)
unknown=for n<-Map.values(p.nodes),n.type==:call,n.meta[:gleam_resolution] in [:indirect,:unresolved],do: %{name: n.meta[:gleam_callee_name],resolution: n.meta[:gleam_resolution],span: inspect(n.meta[:gleam_callee_span]),file: Path.relative_to(n.source_span.file,root)}
File.write!(Path.join(out,"reach.json"),Jason.encode!(%{files: files|>Enum.map(&Path.relative_to(&1,root)),edges: edges,unknown: unknown,build_us: us},pretty: true))
IO.inspect(%{files: length(files),edges: length(edges),unknown: length(unknown),build_us: us})
