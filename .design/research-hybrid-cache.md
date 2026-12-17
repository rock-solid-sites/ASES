# Research: Hybrid Cache Model / Event Sourcing with Git

## Executive Summary

This research proposes a hybrid event-sourcing and CQRS architecture: immutable event files committed to Git form the source of truth, while a local SQLite database is a disposable read model rebuilt or incrementally updated from Git history. Git would provide versioned history and synchronization; SQLite would support indexed queries. This is a proposal, not evidence that the design was implemented or adopted.

The pattern is best suited, according to the source, to moderate write rates, small text or JSON events, local-first operation, and strong audit needs. Its central constraints are Git's single-writer ref updates, replay cost, lack of built-in subscriptions, and limited throughput relative to purpose-built event stores. Cross-aggregate atomic transactions are not provided.

## The Core Pattern

The proposed write path validates and serializes an event, commits it to Git, and optionally pushes it for synchronization. The read path serves queries from SQLite, replaying Git events to build or advance the projection when needed. A pull similarly requires detecting and replaying new commits. The cache is derived state and is not committed.

## Prior Art & Existing Implementations

The document cites Greg Szorc's 2021 analysis of Git as an event store for Mozilla CI as the closest prior art. It reports content-addressed deduplication, packfile compression of 10:1–50:1 for similar text data, roughly 1,500 small-event commits per second on modern SSDs, and a 2–3 second clone for 100,000 events. These are attributed figures from that analysis, not benchmarks of the proposed system. The same account notes concurrency limitations, disruptive garbage collection, and binary-data bloat.

Other cited designs provide related ideas rather than evidence for this exact hybrid: Nicola Greco's 2013 JGit proof of concept used branches as aggregate streams; KurrentDB and Kafka separate append-only logs from projections; Dolt combines Git-like versioning with SQL; Skeema stores desired schema in Git; Kafka Streams uses rebuildable local state; and Ink & Switch's local-first work emphasizes local data and synchronization. SQLite's application-file-format research is cited to support using a database instead of many separate files. The source also attributes file-I/O speed and space comparisons to SQLite.org; treat these as source-reported results, not universal guarantees.

## How Git Maps to Event Sourcing

The proposed mapping treats Git objects and commits as immutable event history, branches as streams, trees as state snapshots, parent links as ordering, and push/pull as replication. Checkout supports historical states, while merge and rebase provide alternatives and reconciliation. The analogy has limits: amending or rebasing changes historical commit identities, and Git ref updates still impose a single-writer contention point.

## Architecture Deep-Dive: The Two-Layer Design

The proposed event store holds versioned JSON or similar files, organized by aggregate and optionally accompanied by snapshots or indexes. The source suggests one event file per commit for atomicity, structured commit messages, optional tags, and signed commits. These are design choices, not reported implementation decisions.

The SQLite layer is a local, ignored cache whose tables and indexes are derived from events. Metadata records the last processed commit and schema version. The cache may be rebuilt from scratch after corruption or schema changes; incremental replay is intended to process only commits after its saved position. Reproducibility depends on deterministic event application and projection logic, which the source assumes rather than demonstrates.

## Write Path: Committing Events as Files to Git

The proposed sequence validates an event, writes its serialized representation, creates a Git commit, updates the branch ref, then optionally synchronizes with a remote. Single-event commits preserve finer atomicity; batching multiple files per commit can raise throughput but reduces atomicity granularity.

The source reports approximate prior-art performance figures: 1,000–1,500 small writes per second on modern NVMe/ext4, potentially 15,000 or more events per second when batching, and around 2 GB of loose objects for one million 2 KB events before packing, with 50–200 MB after packing. It also reports Git garbage collection taking 5–30 seconds for a 500 MB repository and potentially stalling writes. These are reported estimates, not measured results for this design.

## Read Path: Building the Disposable SQLite Cache

On first use, the proposal replays events chronologically into SQLite. Later updates use a saved commit marker to find newer history; schema changes or corruption trigger a full rebuild. SQLite WAL mode is suggested for concurrent readers and writes. The source estimates full replay at about 150 ms for 10,000 events, 1.2 seconds for 100,000, and 15–25 seconds for one million, citing Szorc's benchmarks. Those numbers are estimates and are not validated here.

Potential optimizations include committed aggregate snapshots, batched inserts, and SQLite tuning. The document lists WAL, `synchronous=NORMAL`, a configurable memory cache, 8192-byte pages, in-memory temporary storage, memory mapping, and a soft heap limit as candidate settings; they require workload-specific evaluation.

## Cold-Start Index Building

A fresh clone, removed cache, or schema migration requires rebuilding before reads can use the projection. The baseline is linear replay. Proposed alternatives are snapshot-assisted replay, parallel preparation with serialized SQLite writes, batched transactions, deriving current file state through Git tree operations, or downloading a prebuilt cache and applying a delta.

A synthetic benchmark table in the source compares linear replay (150 ms / 1.2 s / 18 s for 10,000 / 100,000 / 1 million events) with snapshot-assisted (40 ms / 350 ms / 4.5 s), parallel (25 ms / 200 ms / 2.8 s), and downloaded-cache estimates (under 100 ms, network time unresolved). The table is attributed to Szorc and SQLite.org but gives no reproducible test setup; it should be read as illustrative, not established performance evidence.

## Cache Invalidation Strategies

Because the proposed SQLite database is a complete materialization, the design advances it by replaying new events rather than invalidating individual partial-cache keys. Its freshness is represented by the last processed commit. Additive event changes may use null defaults; breaking changes require projector/schema migration or a rebuild. The source claims Git repacking does not invalidate commit markers because object identity is preserved.

The design does not by itself resolve divergent histories or guarantee sequential consistency across aggregates. Merge ordering and projector behavior need explicit handling, especially where events conflict semantically even if their files do not.

## Cross-Platform Filesystem Speed Considerations

The source provides approximate Git operation timings for ext4, APFS, and NTFS and notes dependence on storage, fragmentation, and antivirus software. It also reports SQLite-over-individual-file read advantages—up to 5x on Windows, about 1.5x on macOS, and 1.3x on Linux—attributing them to SQLite.org benchmarks. These figures are source-reported and workload-dependent; no comparative experiment for this proposal is included.

The stated rationale for SQLite is that indexed database reads can avoid directory traversal and per-file overhead, especially on Windows. The source also identifies platform-specific considerations such as antivirus scanning, APFS cloning/compression, and filesystem-dependent `fsync` behavior. Its specific tuning suggestions are hypotheses for evaluation, not universal operational guidance.

## Concurrency Model

The design relies on optimistic concurrency at the Git ref: of two writers based on the same head, one ref update succeeds and the other must reconcile and retry. SQLite WAL is proposed to permit concurrent readers with a single writer. For multiple instances, the source suggests a coordinator or branch-per-worker model followed by merges; the latter trades write contention for eventual consistency.

Git's commit graph supplies history, but does not make cross-aggregate transactions atomic. Mergeable, uniquely named event files can reduce textual conflicts, yet do not ensure that concurrently produced events are semantically compatible.

## Pros / Cons Matrix

The proposed benefits are auditable history, Git-based replication and backup, content-addressed integrity, offline operation, rebuildable projections, indexed local reads, and low server operations overhead. Signed commits and the Merkle structure are described as supporting tamper evidence; they do not alone establish an operational audit or backup policy.

The source's main costs are single-writer contention, cold-start replay, garbage-collection stalls, binary payload growth, schema evolution work, no native pub/sub, possible merge conflicts, and replay-triggered external side effects. It reports a throughput range of roughly 1,000–15,000 events per second depending on batching, versus much higher rates for Kafka or KurrentDB; these comparisons are estimates from the document, not head-to-head tests.

## Implementation Challenges (Detailed)

Concurrent writers require ref-conflict handling and cache synchronization before retry. Large binary payloads are proposed to live in an external object store referenced by content hash, Git LFS, or a separate repository. For high-frequency streams, the source proposes batching, a purpose-built store, or a fast ingest log with Git used for archival.

Other identified challenges include platform file locking, repository size and loose-object performance, and event-schema evolution. Candidate mitigations include schema-versioned projectors, null-safe handling, upcasters, repository partitioning or sharding, and snapshots. Garbage collection can block writes, so scheduling or automatic GC is discussed. These are proposals; no implementation evidence is supplied.

Replaying events can repeat external actions such as email or API calls. The source suggests suppressing effects during replay, using downstream idempotency keys, or separating live notification processing. It attributes this concern to Martin Fowler's event-sourcing material.

## Comparison to Alternatives

Compared with a traditional relational database, Git plus SQLite offers a versioned file history and simpler replication infrastructure but gives up mature multi-writer concurrency and cross-aggregate transactions. Compared with Kafka or KurrentDB, it has lower reported throughput and polling-based synchronization, while requiring less specialized infrastructure. Compared with raw append-only files, Git provides content-addressed storage and push/pull, while SQLite supplies indexed queries. The document presents these as qualitative tradeoffs, not measured comparisons.

## Known Production Deployments & Patterns

The source reports Mozilla Firefox CI use of Git for build and test history based on Greg Szorc's account. This is prior-art evidence for Git-backed event data, not evidence that Mozilla used the proposed Git-plus-disposable-SQLite architecture.

It also names Skeema and Dolt as related production patterns, with Dolt deployments at Liquid Death, Blend, and Decathlon as reported by DoltHub. These examples validate related versioned-data approaches only. The audit/compliance section describes suitability as an assessment, not a confirmed deployment. No adoption of the proposed hybrid design is documented.

## Recommendations for Implementors

The source proposes considering the pattern for moderate write rates (under 100 events/sec sustained and under 1,000/sec peak), small-to-medium text events (under 100 KB), local-first needs, and auditability, when the team is comfortable with Git workflows. It advises against the design for high-throughput streams, required cross-aggregate atomicity, analyst-facing BI integration, or severe disk constraints. These are fit criteria offered by the research, not validated thresholds.

The implementation blueprint proposes defining versioned event schemas, a Git event-store interface, a SQLite projector, incremental cache synchronization, conflict retries, optional signing and remote validation, snapshots, workload tuning, and remote synchronization. No phase is shown as completed or adopted.

## Sources

The research attributes its ideas and figures to Martin Fowler's event-sourcing and event-driven articles; Greg Szorc's 2021 “Surprisingly OK: Git as an Event Store”; Nicola Greco's 2013 Git event-store proof of concept; Neha Narkhede/Confluent on Kafka and event sourcing; SQLite.org's filesystem and application-file-format publications; DoltHub, Kurrent, Skeema, and Ink & Switch. Public references retained from the source include:

- [Greg Szorc, “Surprisingly OK: Git as an Event Store”](https://gregoryszorc.com/blog/2021/04/06/surprisingly-ok-git-as-an-event-store/)
- [Nicola Greco, Git as an Event Store](https://gist.github.com/nicola/tda1766cd3e3b8f669ae)
- [Martin Fowler, Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html)
- [Martin Fowler, “What do you mean by Event-Driven?”](https://martinfowler.com/articles/201701-event-driven.html)
- [Confluent, Event Sourcing, CQRS, Stream Processing, and Apache Kafka](https://www.confluent.io/blog/event-sourcing-cqrs-stream-processing-apache-kafka-whats-connection/)
- [SQLite, “35% Faster Than The Filesystem”](https://sqlite.org/fasterthanfs.html)
- [SQLite as an Application File Format](https://sqlite.org/aff_short.html)
- [Dolt](https://github.com/dolthub/dolt)
- [Kurrent](https://kurrent.io/blog)
- [Skeema](https://www.skeema.io/)
- [Ink & Switch, Local-First Software](https://www.inkandswitch.com/local-first/)

Evidence ranges in the original: executive framing and proposal status (25–68); cited prior art and reported evidence (71–156); Git mapping and architecture (158–279); write/read and benchmark claims (281–413); invalidation, platform and concurrency tradeoffs (414–510); pros, cons and challenges (511–620); alternative comparisons and adoption examples (621–693); fit criteria and proposed blueprint (694–759); source list (737–759).
