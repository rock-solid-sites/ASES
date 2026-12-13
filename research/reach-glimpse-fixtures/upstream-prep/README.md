# Gleam frontend contribution candidate

Target upstream: elixir-vibe/reach, master b4123f70bbb51de7d77019b8964f62e50e36e6ec (Reach 2.8.4).
Related open PR #86 (head 333b89965e15afac0b27739880f8e81c8ed53a6d): general module-qualified caller attribution. Do not submit a duplicate general call-graph correction; coordinate the Gleam-specific change with that PR.

## Scope
Opt-in single source root: preserve module and imported function identities, thread lexical bindings through statements/closures/case scopes, prevent qualified function references from being emitted as calls, retain explicit unresolved sites with name and span. This is not full Gleam name/type/constructor resolution or points-to/effect analysis. No changes to CLI interface or default analysis mode.

## Qualification
- Original independent research: 1,258 tests and 21 properties, zero failures (ASES run 49104674310).
- Run 49105559389: new focused tests red on master (4/4 failing); green on patch (4/4 passing), changed-file formatting and warnings-as-errors compilation passed; independently adapted patch on open PR #86 head passed 64 tests including its existing module-attribution regression tests.
- Run 49105743699: updated optional parser packaging passes 4/4 with Glance and explicitly skips 4/4 without it. Credo found two style issues; initial quality step terminated before remaining checks. Style repair run 49105925371 is separate.
- Glance optional parser requirement: dedicated qualification sets REACH_REQUIRE_GLANCE=1, ordinary CI may skip when parser missing. The regression test file is staged with the candidate, not a replacement for actual upstream CI.

## Proposed contribution message (not submitted)
Gleam aliases, unqualified imports and shadowed callable bindings can currently appear as incorrect call-graph targets, while qualified function values can become spurious zero-argument calls. A small opt-in source-root patch preserves canonical Gleam module identities and distinguishes lexical/indirect calls from direct calls. This overlaps #86 only in general caller attribution; the alternative patch adapts to the current #86 head and retains its behavior. The experimental controls show the exact failures on master and the corrected outcomes. Suggest coordinating caller identity handling before merging; the Gleam-specific test suite is independent of the general issue.

## Review boundaries
Current work is an isolated research contribution candidate, not release approval. Explicitly single-root, atom allocation follows existing Reach conventions; multi-package source identity, unsupported pattern/capture/constructor forms, general lexical proof, downstream SDG uncertainty treatment, and broader target/effect semantics need separate qualification. Do not interpret the lack of a direct edge as independence. Full upstream lint/check/calibration disposition must accompany submission; distinguish existing failures from patch-induced failures using an unmodified baseline if needed. No new permanent service or model invocation.

