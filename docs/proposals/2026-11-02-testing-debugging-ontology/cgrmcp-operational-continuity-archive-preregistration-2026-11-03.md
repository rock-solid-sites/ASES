# cgrmcp operational continuity and archive qualification — preregistration

Date: **2026-11-03**. Status: **prospective**, written before qualification CI. Scope was a separate development-only branch stacked on pinned CodeGraph 1.6.2 PR #30. No production VPS connection or write was authorized. The later [observed acceptance results](cgrmcp-operational-continuity-archive-results-2026-11-05.md) and [historical crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md) distinguish local archive/restore and mocked B2 from later live commit-cache behavior. The old operational migration was superseded.

### Why this round exists

Index reuse, source deduplication, `.git` pruning, and a version-scoped 1.6.2 store had passed bounded correctness tests. Remaining risks were loss of old snapshot-ID access, temporary disk pressure with old/new stores, interruptions during SQLite backup, archive tampering, and lack of independent retention. The proposal explicitly barred migrating 1.6.0 CodeGraph index bytes into 1.6.2 by simple copy.

### Precommitted competing hypotheses and minimum discriminating tests

| ID | Hypothesis or risk | Planned test | Falsifier or blocked conclusion |
| --- | --- | --- | --- |
| M1 | Old and new snapshot IDs are namespace-local; dual-service handover might preserve access without unsafe remapping. | Run independent old/new instances against separated roots, index the same Git revision, query old ID against each, assert new store never routes to old index, and retain legacy endpoint access. | Old ID reaches the wrong engine or prior service cannot resolve it. |
| M2 | Disk preflight can report planned coexistence without pretending to forecast future growth precisely. | Read-only manifest inventory, unique allocated footprint and `statfs`; clear MiB/GiB display, configurable conservative headroom, forced negative controls, isolated roots. | Dry-run writes, symlink following, misleading free-space claim, or simulated insufficient-space case passes. |
| M3 | Abrupt termination during real SQLite backup will not corrupt source or make incomplete snapshot ready. | SIGKILL backup subprocess on a large WAL-active source; check source hash/`quick_check`, staging invalidation, retry/restore, and absence of ready manifest. | Unexpected source change, false readiness, corrupt retry, symlink, or unbounded child survival. |
| M4 | Repeated concurrent WAL writer/reader overlap remains consistent. | Staggered read-only backups against independent WAL writer; `quick_check`, gap-free transaction sequence, and 1.6.2 scoped worker controls. | Missing committed rows, non-monotone snapshots, indefinite lock, or corrupted source/writer. |
| M5 | Cold snapshot archive can be restored without overwriting an existing store registry. | Portable snapshot-scoped archive with SHA-256 manifest, path validation, verify-before-import, wrong-version rejection, interrupted/truncated/tampered archive tests; restore only into a new empty store. | Partial/invalid restore appears ready, existing manifest overwritten, corrupt archive passes, or traversal occurs. |
| M6 | Temporary CI evidence can be uploaded/downloaded and hashed; durable B2 requires real authorized credentials and bucket. | Offline artifact roundtrip and S3-compatible adapter against local mock; claim no remote B2 success absent authenticated readback. | External archive claimed without real verification or unexpected deletion. |

### Frozen boundary decisions

A read-only preflight must not delete, modify, or freeze a running service. Production filesystem location must be confirmed from the actual host/provider, not inferred from repository paths or memory. Preserve old snapshots and a route to the original engine for long-lived sessions; never silently redirect a colliding commit-only ID across engines. Source-only bridging was optional and separate from graph exploration.

An archive meant only a portable verified backup, not live eviction. A compressed copy alone could not justify erasure; B2 upload, download, credentials, retention, cost, and restart were separate gates. Restore required exact CodeGraph producer/extraction identity. A whole by-ID registry must not be merged into a populated store; if mixed-version safety required broader identity redesign, keep separate engine scopes.

Record failed and passing CI runs separately; do not convert environment failures into model correctness. Compare total elapsed time and storage only from measured values; make no CPU, RAM, or electricity savings claim without direct instruments.

### Stop conditions

Unexpected legacy mutation, symlink escape, cross-version graph served, incomplete SQLite published ready, archive traversal, evidence written to production, or uncontrolled storage deletion stops promotion. Deployment, remote B2 readback, and active-session cutover remained blocked until prerequisites were actually accessible. This was a local evidence-method proposal, not a global ASES Kernel-0 or Processor rule.
