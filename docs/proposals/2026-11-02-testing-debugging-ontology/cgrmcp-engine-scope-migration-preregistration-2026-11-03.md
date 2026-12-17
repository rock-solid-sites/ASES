---
date: 2026-11-03
status: prospective before implementation
type: ASES local experimentation preregistration
scope: cgrmcp version-scoped migration, compatibility guard and cost/retention optimization controls
authority: research; no production merge/deployment
---

# cgrmcp versioned store and migration — pretest hypotheses

This historical preregistration addressed a specific risk: CodeGraph 1.6.0 lost 14 Go type-to-method `contains` relationships that appeared in two independent cold builds, while an isolated 1.6.2 test on the same source did not reproduce the loss. Source review found cgrmcp ready-manifest lookup keyed by repository and commit rather than engine identity, creating a possibility that an in-place package upgrade could serve a graph built by an incompatible engine. The [observations and later crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md) record scoped controls and versioned results. This plan did not establish universal 1.6.2 correctness or authorize deployment.

## Hypotheses, alternatives and discriminating controls

| ID | Hypothesis | Proposed falsifier |
| --- | --- | --- |
| V1 | Version-scoped roots isolate registries, snapshots, mirrors, locks, and temporary files without rewriting legacy data | Same URL/commit under two engine scopes must produce separate registries; legacy tree and DB hash stay unchanged |
| V2 | An engine identity check blocks stale ready graphs even in a shared legacy root | Inject a 1.6.0 ready manifest into a 1.6.2 manager; `repo_open` and `resolveSnapshot` refuse it, while `repo_status` reports metadata truthfully without writes |
| V3 | Opt-in `CGRMCP_VERSIONED_STORE=1` is deterministic and fails closed on malformed versions or symlinked scope paths | Invalid version refuses startup before store initialization; valid version creates only an isolated child path |
| V4 | A fresh scoped 1.6.2 store can index and serve repository MCP calls and restart cleanly | Two-commit smoke test, source/graph oracle, restart, and unchanged legacy store |
| V5 | Reuse is not always cheapest and may increase retained database pages | Compare full init, sync plus backup, and safe source hardlink dedup with allocated bytes, time, changed-file ratio, and peak disk; do not generalize from three small repositories |
| V6 | Actual executable identity matters even if configuration claims another version | Mismatched engine identity or unsafe custom executable is denied or verified at startup |
| V7 | A promoted scoped store cannot inherit old manifests or cache evidence | Clean-room and adversarial prepopulated fixtures must show no cross-version reuse across restart |

## Implementation choices frozen

The plan prohibited copying old SQLite indexes across CodeGraph versions. It proposed an empty, opt-in, version-qualified store, preserving the old store for rollback and read-only verification. An incompatible ready index would return `snapshot_not_ready` with `details.reason=engine_mismatch`; the manifest would not be rewritten. `repo_open` cached lookup would also reject it, while `repo_status` could accurately report old metadata.

A scoped path such as `<configured base>/engine-scopes/codegraph-v1.6.2` would use bounded version strings and reject symlinked scope components without exposing absolute paths in tool errors. Production was to remain on its current package/store; a development-only 1.6.2 dependency and lockfile change would be a separate step. The 1.6.0 Go failure would remain negative evidence, and the testing/debugging ontology was being applied locally rather than adopted as a general Processor contract.

## Stop conditions

No branch merge was proposed if a stale ready graph remained queryable under an incompatible engine, scoped startup altered old files, migration exposed a partial-ready manifest, engine identity could not be attested, a scope traversed an unverified symlink, or end-to-end testing crossed store boundaries. Failed runs and exact inputs were to be preserved, with fixture errors classified separately. GitHub artifact retention was not an independent archive; status remained `ARCHIVE_NOT_VERIFIED` pending durable read-back. The linked observations document supplies later evidence; this preregistration itself records controls, not their execution or a service migration.
