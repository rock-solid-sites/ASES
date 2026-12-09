# Reconciliation composition — measured result

2026-12-09, ASES-39/WNASES-61; related ASES-25/UNDERCOMP-1. Frozen plan aad5354, executed source febbaf53e26813a4ec9133a315a3dfa63cea3710. [Public CI 48234091115](https://github.com/rock-solid-sites/ASES/actions/runs/48234091115) succeeded 05:11:19–05:12:42 UTC; optimized Rust 1.100.1 / bundled SQLite 3.46.0. Pinned actual reference ba0d97904e35d79aa76fbe9815c98537df1c29c3 and existing launch boundary patch. No heavy VPS execution, live provider access, paid runner, new ledger, runtime cache or deployment. Local bounded watch expired without cancelling CI; checkout Node deprecation warning did not fail run.

## Actual source and candidate

Existing Store::balances invokes Store::balance for each meter and queries usage totals per active reservation. Bulk SQL uses grouped usage by meter/job for both local totals and reservation accounting; latest report selected by observed_at DESC,rowid DESC; recent usage strictly after known watermark. Active unspent reservation aggregated with per-job clamp, closed/expired excluded. All meters including empty rows retained; original Meter decode, exact checked Rust balance arithmetic, freshness and ordered Balance fields reused. The test installation factors arithmetic out of original path; the successful original query sequence is unchanged but ordering of errors for simultaneously invalid data may differ. No change to production code or single-meter admission. The candidate is a unit-test module in the restored reference. Existing full regression suites exercise the factored baseline, not replacement of all production calls with the candidate.

Four targeted new green methods: exact report watermark/tie and local dominance/no report, active reservation/overrun/unknown coverage/stale boundary, empty/deficit/overflow, 30 successive snapshots after usage/report/job changes. Complete serialized Balance vector comparison against baseline and separately specified fixture assertions. Four intentional mutant queries each failed the exact vector assertion: inclusive watermark, wrong tie order, omitted clamp, included closed/expired claims. 4/4 new methods +48/48 control +9/9 boundary =61 passing methods, plus benchmark method. Five existing lib tests not run; other targets/property tests not run. Positive evidence for bounded nonnegative schema-valid records, not full behavior for malformed or corrupted database. Overflow refusal parity for two cases, not exact exception category or precedence.

## Measured warm snapshot cost

Same fixture across four arms per workload, 7 repeats, alternated index state/arm order. 9 workload groups (3/30/300 meters x 0/15/50 jobs/meter), 252 read measurements, 14 separate write measurements. Fresh synthetic DB rows with half active or slightly more, active overrun, external use and varied report coverage; scales existing 15-job history pattern, not actual production volumes. Actual ledger tables and actual baseline queries, synthetic setup via SQL for isolation, no claim of valid lifecycle history for every benchmark row. Time includes deferred snapshot, DB execution, decode and complete vector assembly, not input construction/index creation/result verification. Wall and process CPU captured, exact output parity checked each read. No cold start/RSS/peak temp storage or full provider reconciliation measurement.

| meters | jobs/meter | original | bulk | original indexed | bulk indexed |
|---:|---:|---:|---:|---:|---:|
|3|0|0.0447|0.1422|0.0440|0.1478|
|3|15|0.1470|0.2249|0.1292|0.2211|
|3|50|0.6821|0.3133|0.3061|0.2941|
|30|0|0.2848|0.1540|0.3032|0.1503|
|30|15|1.9103|0.7618|1.4480|0.6456|
|30|50|8.0801|1.6926|3.8347|1.4258|
|300|0|2.7368|0.3903|2.7497|0.3748|
|300|15|43.8904|5.9551|39.0527|5.4498|
|300|50|174.1241|17.6400|127.8172|15.0650|

All values median elapsed ms. Largest synthetic case 15300 usage rows /15000 claims /7800 active. Bulk 9.87x faster with same existing indexes; bulk indexed 8.48x faster than original indexed; best observed path 91.35% lower elapsed vs original. Original logical SELECT invocations there 1+4*300+100+7800=9101; bulk one SELECT with multiple internal scans/grouping/materialization, not one physical scan. Query plans show original per-claim usage search scans meter index without job predicate until additional (meter_id,job_id) index; bulk materializes grouped usage, still scans usage separately for recent coverage. Index removes group sort in one branch; original benefits too. Small (3 meters 0/15 jobs) bulk slower; crossover not universal. No adaptive threshold chosen.

Index write control: 300 raw usage inserts plus commit on fresh 30x50 ledger, median 1.1333ms unindexed vs 1.3189ms indexed (16.4% more elapsed); CPU medians 0.9059/1.0737ms. Index creation excluded; no per-receipt controller overhead, long-term storage or update/deletion measurement. No decision to add index to production.

## Decision and next

Unlike cheap-rule caching, this reduces repeated work within a single authoritative snapshot, with actual measured benefits on larger workloads and no stale derived state. Prefer evaluating bulk read-only reconciliation as a candidate rather than adding a cache; retain original path for small scopes and single-meter admission. Before promotion, directly route existing reconciliation integration suite through bulk candidate and qualify full error semantics, memory/temporary-storage and concurrency/recovery behavior; no actual runtime promotion here. Then evaluate source-driven affected-meter recomputation against optimized bulk full (include write/delta metadata cost), and immutable snapshot specialization of existing portfolio_harness_v2.py / portfolio_oracle_v1.py: options() currently calls full validate() for every candidate; beam() rebuilds metric/task mapping and sorts repeatedly. Snapshot-wide validation, mode/route/time compatibility and reusable search state can be separated without altering feasible sets, candidate ordering, tie break or plan quality. Keep independent final validator; any advisory reuse bound to exact immutable snapshot. Do not overclaim actual provider monitoring savings; provider observation collection remains separately qualified and its costs not measured. No language selection.
