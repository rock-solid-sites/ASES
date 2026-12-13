defmodule Reach.GleamBindingRegressionTest do
  use ExUnit.Case, async: false

  @moduletag :gleam_native

  for p <- Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin"), do: :code.add_patha(to_charlist(p))

  unless Code.ensure_loaded?(:glance) or System.get_env("REACH_REQUIRE_GLANCE") == "1" do
    @moduletag skip: "optional Glance parser not installed"
  end

  setup do
    for p <- Path.wildcard("/tmp/glance/build/dev/erlang/*/ebin"), do: :code.add_patha(to_charlist(p))
    assert Code.ensure_loaded?(:glance), "build the optional Glance parser before this suite"
    root = Path.join(System.tmp_dir!(), "reach-gleam-bindings-#{System.unique_integer([:positive])}")
    File.mkdir_p!(root)
    on_exit(fn -> File.rm_rf!(root) end)
    File.write!(Path.join(root, "left.gleam"), "pub fn value(x: Int) -> Int { x + 10 }")
    File.write!(Path.join(root, "right.gleam"), "pub fn value(x: Int) -> Int { x + 20 }")

    File.write!(Path.join(root, "fixture.gleam"), """
    import left as l
    import right.{value as other_value}
    pub fn aliased(x: Int) -> Int { l.value(x) }
    pub fn later_shadow(x: Int) -> Int {
      let before = other_value(x)
      let other_value = fn(y) { y + 30 }
      before + other_value(x)
    }
    pub fn indirect(f: fn(Int) -> Int, x: Int) -> Int { f(x) }
    pub fn reference(x: Int) -> Int { indirect(l.value, x) }
    """)

    project = Reach.Project.from_sources(Path.wildcard(root <> "/*.gleam"), gleam_source_root: root)
    %{project: project}
  end

  test "qualifies module aliases", %{project: p} do
    assert {:left, :value, 1} in Graph.out_neighbors(p.call_graph, {:fixture, :aliased, 1})
  end

  test "keeps earlier imported call and excludes subsequent shadow call", %{project: p} do
    targets = Graph.out_neighbors(p.call_graph, {:fixture, :later_shadow, 1})
    assert targets == [{:right, :value, 1}]
    assert Enum.any?(Map.values(p.nodes), fn n ->
      n.type == :call and n.meta[:gleam_resolution] == :indirect and
        n.meta[:gleam_callee_name] == "other_value"
    end)
  end

  test "does not model function reference as zero-argument call", %{project: p} do
    assert Graph.out_neighbors(p.call_graph, {:fixture, :reference, 1}) ==
             [{:fixture, :indirect, 2}]
  end

  test "retains unresolved higher-order sites", %{project: p} do
    assert Enum.any?(Map.values(p.nodes), fn n ->
      n.type == :call and n.meta[:gleam_resolution] == :indirect and n.meta[:gleam_callee_name] == "f"
    end)
  end
end

