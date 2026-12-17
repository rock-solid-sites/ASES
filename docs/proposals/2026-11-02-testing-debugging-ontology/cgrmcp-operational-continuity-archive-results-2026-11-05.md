---
date: 2026-11-05
type: ASES experimental results, retrospective after CI
status: development-only: five green workflows; production cutover and real B2 unverified
baseline: cgrmcp pinned CodeGraph 1.6.2, draft PR #30
experiment: cgrmcp operational continuity / versioned IDs, draft PR #31
preregistration: cgrmcp-operational-continuity-archive-preregistration-2026-11-03.md
---

# cgrmcp operational continuity and archive — observed acceptance

**Historical status:** This retrospective summarizes local development evidence only. Five green workflows did not verify production cutover, a real Backblaze bucket, or durable remote archive retention. The [historical crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md#local-reconciliation-historical-indexing-identity-and-continuity-research-2026-11-26) distinguishes these tests from later live Actions/B2 cache behavior. The legacy service is retired and old operational recommendations are superseded. The prospective [preregistration](cgrmcp-operational-continuity-archive-preregistration-2026-11-03.md) preceded implementation; this results record was committed November 5, after the November 3 tests. The public snapshot-ID collision hypotheses were preregistered separately. Draft [PR #31](https://github.com/rock-solid-sites/ases-plugins/pull/31), based on draft [PR #30](https://github.com/rock-solid-sites/ases-plugins/pull/30), remained unmerged. Tests ran in isolated GitHub Actions, not on the VPS and without actual B2 access.

## Final confirmed evidence (November 3, 2026)

| Test | CI run | Result and qualified scope |
| --- | --- | --- |
| Read-only migration inventory | [41718127696](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41718127696) | PASS: six preflight, five engine-scope compatibility, and two older concurrency/crash controls. Old ready snapshots remained byte-unchanged; simulated no-space, invalid registry, cross-version ID collision, and symlink paths were rejected. |
| Two simultaneous MCP endpoints | [41718127659](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41718127659) | PASS: actual CodeGraph **1.6.0 legacy** and **1.6.2 scoped** binaries indexed, read, and explored the same pinned Git commit. Public IDs differed; each rejected the other's ID; old DB SHA-256 stayed identical. |
| Bounded archive and genuine MCP restore | [41718127634](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41718127634) | PASS: five archive integrity/negative unit tests; SQLite online backup exported into an approximately **251 KiB gzip, 43 members**, then restored to a new empty engine-scoped store with checksum/version/extraction/ID checks. A separate MCP server read and explored it without a local Git mirror. |
| Native backup crash and WAL | [41718127547](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41718127547) | PASS: SIGKILL during real backup of an **11.9 MiB** SQLite source left source bytes unchanged, purged partial stage, and left indexing manifest failed with attempt preserved; verified retry had **2,700 rows**. Four simultaneous WAL backups captured consistent **29, 33, 35, and 35-row** committed prefixes while writer completed **400** rows. |
| B2 Native API v4 adapter | [41718127604](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41718127604) | **MOCK PASS; REAL NOT_RUN**: mock scope-restricted authorization, upload, readback by file ID, and SHA-1/SHA-256 verification passed; wrong permissions, host, data, and object path failed. No actual credentials, bucket upload, or remote readback was tested. |

All five workflows were green at branch revision prefix `bee0b820`. Earlier CI failures remain in the record, including an assertion expecting only engine mismatch when the stronger scoped-identity mismatch occurred. The assertion was adjusted to accept either fail-closed denial; rejection of a wrong-version archive remained required.

## Hypotheses and decisions

**M1 and I1–I4, session continuity and identities:** Supported for two simultaneous local MCP instances. The previous `snapshot_id` combined repository, Git commit prefix, and truncated URL hash, so separated engine stores could expose the same public identifier. The opt-in versioned store added a 10-hex CodeGraph producer-version digest to the prefix while retaining the 12-hex SHA/6-hex URL suffix and frozen character grammar. Unscoped legacy stores retained the old algorithm. Both servers rejected the other's ID. This supports preserving access to an old endpoint for old conversations; it does not supply a production session router or automatic ID translation.

**M2, disk admission:** Supported only as a conservative read-only preflight instrument, not as proof peak indexing fits. `migration-preflight.mjs` inventories manifests, registry versions, source/ready counts, allocated storage, and independent scope, with MiB display. Under the fixture's 128 MiB Git mirror cap, the bounded 3× mirror + 512 MiB heuristic is **896 MiB**. A separate coexistence reserve uses `max(floor, 1.5× observed legacy unique allocation + 512 MiB)`. Neither bounds checkout, SQLite growth, or dual-store peak. Actual host free space and snapshot inventory were not measured.

**M3/M4, crash and repeated WAL:** Supported for the observed cases only. Source hash, `quick_check`, and contiguous sequences survived the native in-progress backup kill; interrupted staging never became ready and a later normal backup worked. Four simultaneous online-backup consumers during a live WAL writer returned consistent committed prefixes without writer failure. This does not cover arbitrary instruction-boundary crashes, OOM, multi-hour contention, or multiprocess registry races.

**M5, cold archive:** Supported for one small synthetic fixture and a real MCP reopening. `snapshot-bundle-export.mjs` exported source plus bounded SQLite backup, excluded the Git mirror, and deleted nothing. `snapshot-bundle-restore.mjs` required detached SHA-256, exact versioned ID, manifest engine/extraction identity, per-member hashes, and `quick_check`; it accepted only a new empty destination. Negative tests rejected wrong hash, missing metadata, symlink, duplicate members, traversal, wrong engine, and populated destination. A partial restore could leave an unreferenced published snapshot if later manifest/registry publication failed. There was no automatic remote recovery or eviction: the archive was local and temporary, not an independent durability guarantee.

**M6, B2 retention:** Mock pass only; real service not run. The adapter followed the B2 v4 authorization, bucket upload URL, upload receipt, and download-by-file-ID pattern with hash verification and no-delete API. The stub established protocol behavior only. Real bucket restrictions, provider failures, billing, latency, upload/readback, retention, and remote restore require authenticated access and a selected destination. External archive remained `ARCHIVE_NOT_VERIFIED`; no archived evidence should be claimed.

## Recommendations and remaining blockers

The recommendation was to preserve draft #31 atop the development stack, not merge to production, delete old snapshots, or enable automatic archive eviction. The 1.6.0 missing-14-Go-edges negative fixture was to be preserved. Before any live cutover, the active binary/version, root, free and allocated space, old snapshot count, live session and endpoint layout needed actual host inspection; no workflow did this. A future cutover would need to keep old 1.6.0 requests on their old service, direct 1.6.2 requests to versioned IDs and fresh clean indexes, establish observed peak headroom, and verify rollback without rewriting stores.

The preregistration specified that remote archive qualification would require a B2 key restricted to one bucket/prefix with `writeFiles` and `readFiles`, a selected bucket ID, isolated test object, detached checksum, and download evidence. No credentials or real bucket were supplied, so real readback was not completed. Other unresolved risks included symlink replacement between validation and file operations, SQLite size limits, large cross-language repositories, heavy concurrent readers/writers, and a crash after snapshot rename but before by-ID registry publication.

The project-local result suggests producer version can belong in a public derived-result address when clients retain references across endpoint cutovers. It does not establish a global Processor policy. **Status:** five local GitHub Actions workflows passed; no production process or stored snapshot changed; no real Backblaze request was issued.
