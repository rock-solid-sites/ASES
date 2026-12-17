# Versioned snapshot identity — historical preregistration (2026-11-03)

Separate stores alone did not prevent an identity collision: the old public ID combined repository name, commit SHA prefix and truncated URL hash, without index-producer identity. The same commit indexed by CodeGraph 1.6.0 and 1.6.2 could receive the same ID. An endpoint switch could therefore silently change graph identity. Endpoint affinity is necessary for old IDs; version-scoped identity is an additional guard.

## Frozen hypotheses and falsifiers

- I1: an opt-in producer namespace yields distinct, deterministic, protocol-valid IDs while leaving legacy generation unchanged (80-character prefix limit; 12-hex SHA and 6-hex URL suffix retained).
- I2: the new endpoint rejects the old ID; the original endpoint retains its legacy ID.
- I3: an imported unnamespaced ready manifest cannot pass the versioned cache fast path, even with a claimed 1.6.2 version.
- I4: original unscoped provenance and compatibility tests remain unchanged.

Equal IDs, cross-scope acceptance, ambiguous routing, falsely accepted mismatches or invalid new IDs falsify the proposal. No legacy ID reassignment, store mutation or production cutover was authorized.

## Subsequent evidence and current applicability

The [November 5 local continuity results](cgrmcp-operational-continuity-archive-results-2026-11-05.md) and [historical crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md#local-reconciliation-historical-indexing-identity-and-continuity-research-2026-11-26) report distinct IDs, mutual endpoint rejection and an unchanged old database. They do not establish production session routing or old-ID migration.

The old cgrmcp service/plugin is retired. The [current CodeGraph research skill](../../../skills/current/codegraph-repository-research/SKILL.md) and [implemented revision-selection proposal](../2026-11-26-codegraph-revision-selection.md) use exact source commits and producer-qualified cache identity, not the former public snapshot-ID protocol. This preregistration is historical evidence, not a current migration plan.

## Retained research qualifications

The pre-observation predictions are preserved as historical hypotheses. Existing legacy IDs were to remain unchanged and old `by-id` entries were not to be reassigned. The replacement research route is not a test of the old snapshot-ID namespace or cross-endpoint identity semantics: do not infer these preregistered outcomes from it. The historical service/plugin was retired on the evidence disposition recorded on December 2; the old [retirement archive](https://github.com/rock-solid-sites/ases-plugins/tree/5f699608342ebabd0efb36cf8500dfe36763ad17/archive/superseded/cgrmcp-2026-11-26) is optional provenance, not a current dependency.

No production cutover or data deletion was authorized.
