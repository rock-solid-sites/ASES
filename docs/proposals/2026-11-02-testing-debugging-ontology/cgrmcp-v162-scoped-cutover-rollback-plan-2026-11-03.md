---
date: 2026-11-03
type: ASES development rollout and rollback proposal
status: NOT EXECUTED; requires operational preflight and explicit production approval
scope: cgrmcp CodeGraph 1.6.0 to 1.6.2
---

> **Historical status (2026-12-02): NOT EXECUTED.** This was a proposal, not a deployment order. The cgrmcp service and plugin have since been retired; the proposed dual-endpoint/live-store cutover is superseded as an operational plan, not proven executed or unnecessary for historical data recovery. Current public-repository guidance is the [CodeGraph repository research skill](../../../skills/current/codegraph-repository-research/SKILL.md). See the [implemented revision-selection proposal](../2026-11-26-codegraph-revision-selection.md) and [retirement archive](https://github.com/rock-solid-sites/ases-plugins/tree/5f699608342ebabd0efb36cf8500dfe36763ad17/archive/superseded/cgrmcp-2026-11-26). No old service restart, reconnect, migration, deletion or test is authorized by this historical plan.

# cgrmcp CodeGraph 1.6.2 scoped cutover and rollback gates

**Authority:** a plan, not a deployment order. Development PR [#30](https://github.com/rock-solid-sites/ases-plugins/pull/30) was unmerged. The [observed results](cgrmcp-engine-scope-migration-results-2026-11-03.md) report exact pinning, version-isolated registries, fail-closed mismatched-ready routing and bounded sampled benefits. The CodeGraph 1.6.0 Go fzf 14-edge loss remains a negative regression.

## Preconditions

1. Identify the actual cgrmcp host, process/container, executable SHA-256 and `--version`, root, flags, endpoint, open chats and snapshot IDs, repository/commit use, and available disk. Verify deployment identity instead of assuming cgrmcp’s sandbox store is the development VPS.
2. Snapshot and independently verify the legacy store without changing it. Preserve manifest, by-ID registry, Git source and CodeGraph SQLite databases. A live WAL database requires online backup or a fully quiescent archive, not raw file copying.
3. Calculate temporary headroom for both old and fresh 1.6.2 roots, mirrored sources, staging and restored SQLite pages; compare against the configured disk-admission floor. Do not assume cross-scope source deduplication.
4. Pin and inspect package/lock, Node runtime, actual binary/version, extraction metadata and scoped root. Do not combine a custom executable override with experimental scoped/reuse flags. Initially leave source dedup, pruning and reuse disabled to isolate correctness.

## Development acceptance then cutover

5. Start an independent development service on a fresh `engine-scopes/codegraph-v1.6.2` root. Clean-index representative exact Git commits; never copy, relabel or rename 1.6.0 SQLite into the new scope.
6. Check snapshot manifest identity, completion, engine version and build/extraction metadata; compare source reads and complete graph queries against clean 1.6.2 indexes, including the pinned fzf negative regression. Include Git SHA-256 and live remote transport.
7. Replay all four MCP tools, concurrent clients, long-lived sessions, interrupted work and restarts. Insert a wrong-engine ready manifest and verify `repo_open`, `repo_explore` and `repo_read` fail closed while `repo_status` remains factual.
8. Measure source dedup, Git metadata pruning and incremental reuse separately and together, with unique allocated disk and total task time. Preserve the 1.6.0 Go negative result and full 1.6.2 graph-parity gates; green status alone is not evidence to enable reuse.
9. Define transition for old conversation snapshot IDs, which belong to the previous store registry. Retain an old-engine read route until clients transition or a retention deadline is agreed. Never silently reroute an old ID to an unrelated 1.6.2 index.
10. Only after operator approval, change the active endpoint/runtime target. Monitor query parity, task latency, RSS, SQLite/WAL errors, disk admission and error taxonomy; keep old service and data recoverable during acceptance.

## Stop, rollback and evidence

Stop promotion on any missing edge, stale graph served, increased errors, inaccessible legacy IDs, failed disk admission or invalid source manifest. Revert routing to the old service without mutating either store; scoped paths make rollback a routing/configuration decision, not an index downgrade.

Retain original failures and decisions. Durable evidence retention would require publishing raw CI evidence and verified readback to an independent destination; the 30-day GitHub artifact readback was insufficient for long-term archival. Storage consolidation, cold Brotli/gzip SQLite archival and B2 upload/download/delete were separate experiments and NOT_RUN for this proposal. No live or historical ready snapshot should be deleted without verified replacement and explicit operator approval.

**Open question recorded at the time:** could read-only cross-version source-only retrieval preserve old chats’ raw file access while refusing stale graph exploration? The implementation blocked both in an incompatible shared store; separate old-engine serving was the simplest proposed initial rollback design.
