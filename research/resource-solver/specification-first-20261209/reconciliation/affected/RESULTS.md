# Transaction-derived affected-meter projection — results

2026-12-09, ASES-39/WNASES-61, ASES-25. Frozen plan 07b2fdf51e2f224e04e8dbaf6eb5458eb8b9b5a1, executed packet 802d51595dc3de02a7be64ec3956ccb32e8ce6a7. [CI 48299591352](https://github.com/rock-solid-sites/ASES/actions/runs/48299591352) success 12:14:50–12:17:06 UTC; Rust 1.100.1, SQLite 3.46.0, resolved Cargo.lock SHA-256 6fa48a523ff3781e746c55645dcc2774eb73b08eb40bafe89b9649db51a7a11b (not same lock as prior bulk run). Pinned actual ledger plus prior qualified launch patch and bulk query; no new ledger, live provider, paid runner, actual authorization, deployment or heavy VPS compilation.

Test-only revision table and triggers on meters, claims, usage_events, provider_reports insert/update/delete and job-state updates. OLD and NEW meter revisions both advanced on updates, including same-meter updates; tombstones kept. The cache lifetime is bound to a Store borrow and begins empty. Read revision membership and per-meter original balance computation in same deferred snapshot, then publish next cache only after commit. On error clear cache. Freshness recalculated from retained typed Meter and current requested time, not cached as static. Cold path actually recomputes per-meter with original Store::balance (not one bulk statement), and each changed-meter decode currently occurs twice. These are concrete candidate costs, not optimized full fallback. Diagnostic result is complete ordered Balance vector. No runtime authority cache.

## Qualification

Two new test methods, 4 prior bulk, 48 control, 9 boundary passed (63 green methods plus benchmark). Four intentional defects failed at exact complete diagnostic vector comparison: old-side usage move, report deletion, stale freshness, job state. Tests cover usage insert/update/move/delete, claim insert/update/move/delete, two-meter state close/reopen/expire, tied report selection and watermark change, report deletion, limit/guard/period/TTL, delete/reinsert meter, exact expiry and clock rollback, transaction rollback, separate connection insertion, original observe_usage duplicate replay, overflow refusal and invalidation/recovery, missing version failure. Independent expected values for usage, report, available capacity, freshness, membership; original bulk as comparison. Original control/boundary suites use factored baseline without triggers; they are not evidence that every production mutation has been qualified with triggers. Synthetic direct mutation fixtures bypass ordinary lifecycle to isolate read semantics. New tests not a process crash/power loss or concurrent-writer proof.

## Cost

3/30/300 meters, 15 synthetic historical jobs per meter, 30 snapshots, 3 change patterns, 3 arms and 7 cyclic-order repeats, 189 timings. Each run on fresh identical fixture with extra (meter_id,job_id) usage index and claims(meter_id,job_id) index in ALL arms. Initial fixture/index/trigger construction excluded; all 30 write transaction/commit and read+complete vector costs included. No actual workload frequencies or provider latency inferred. Complete per-snapshot parity verified in separate affected history for all 9 groups; final exact output parity on every timed run. CPU/wall measured; no process RSS/cold-open or index storage measurement.

| meters | pattern | bulk ms | bulk + triggers ms | affected ms |
|---:|---|---:|---:|---:|
|3|unchanged|6.646|7.146|0.671|
|3|sparse|17.211|18.054|12.146|
|3|dense|18.342|19.377|16.411|
|30|unchanged|23.584|23.845|2.980|
|30|sparse|34.882|36.988|16.004|
|30|dense|58.626|61.242|80.125|
|300|unchanged|229.411|229.331|27.183|
|300|sparse|250.257|247.435|43.245|
|300|dense|489.011|418.741|842.428|

300 sparse 9000 -> 329 meter calculations (96.34% fewer), 5.79x elapsed speedup vs no-trigger bulk; unchanged 9000 -> 300, 8.44x. Dense 9000 each; affected 1.72x slower vs no-trigger bulk, 2.01x vs same-trigger bulk. CPU confirms broad direction. Trigger-only control sometimes faster on wall despite more work (dense 300 CPU 353.340 -> 387.702ms); do not infer negative trigger cost from noisy commit latency. Raw results retained; no thresholds chosen.

## Limits / next

Retain bulk full as authoritative reference, affected as diagnostic candidate for sparse change; qualify a bulk cold/dense fallback against held-out mixed-density histories, including complete metadata cost and cross-process writer concurrency. No production adoption of revision table or index. Trigger coverage assumes trusted writers, ordinary INSERT/UPDATE/DELETE/upsert with existing FK schema; REPLACE implicit deletion semantics, schema migration, trigger removal, arbitrary direct metadata writes, open-connection database replacement, revision overflow fault injection and backups/restores unqualified. Version check rejects invalid/missing revisions; not a corruption detector. Job identity changes with existing FK constraints not generalized. Persistent tombstone growth and cache size need measuring. Neither freshness nor cached balance establishes authorization. Existing project-derived planning corpus inventory: TripN D/S 18-stage graph and separate H-tier observed Actions job; HMS/ASES/plugin families proposed, no historical resource measurements in those proposed seeds. Separate project replay experiment under planner/project-derived. No language selection.
