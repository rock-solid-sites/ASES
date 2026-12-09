# Project-derived portfolio replay: TripN/Beds24

2026-12-09, ASES-39/WNASES-61, ASES-25. Frozen plan 3182005; executed source f615ab476174e01a8cb65e3640681806253f7643. [CI 48299953793](https://github.com/rock-solid-sites/ASES/actions/runs/48299953793), success 12:16:55–12:18:47 UTC, Python 3.14.4 hosted Linux. First workflow dispatch returned 404 before registration; subsequent dispatch succeeded. No production actions, actual project work, live credentials or paid runner.

## Provenance and boundary

Existing docs/research/fixtures/tripn-beds24-document-derived-v0.json supplies 18 stage identities and dependency edges, D-tier reconstructed planning graph, not observed chronology. Existing tripn-synthetic-s0.json supplies S-tier durations, millicores and MiB (all stage slots=1, total duration 210 ticks). Exact graph identity/edge equality checked before transformation. Capacity cases 2 CPU/4 GiB/2 slots and 4 CPU/8 GiB/4 slots match the original benchmark_tripn_s0.py's non-outage cases. Horizon 210, common deadline, unit completion value, symbolic local unpaid mode; chosen for this portfolio objective, not original makespan optimization. No claim of real VPS capacity, provider eligibility or current project status. The historical H-tier Actions observation (2026-10-26, job 121411681468, approximate elapsed 79.502s and build-all step 46.469s) remains separate; no inference of per-stage CPU/RAM/durations or billing from it. Other corpus families HMS, ASES and plugins are proposed, not fully qualified observed fixtures.

## Qualification and performance

Four configurations: both greedy and beam width 5 at two capacities. Original unchanged planner, retained specialization and delayed streaming. Exact offered/retained trace and selected ordinal parity, exact final plan vs original, state construction count against independent survivor count; original independent oracle and separate tick-by-tick CPU/RAM/slot and precedence checks. All 18 stages placed, identical output for every arm in every run. Benchmark timing includes preparation, ranking, complete plan and original final verification; additional independent tick checks after timer. Seven cyclic repetitions per arm, 84 elapsed/CPU observations, 12 separate tracemalloc peaks. No RSS/real workload measurements, no new mutation test in this replay (prior 8 red variants and 30 regressions are earlier evidence). The project fixture itself is unchanged.

| capacity / search | original ms | retained ms | stream ms | stream speedup | stages | makespan ticks |
|---|---:|---:|---:|---:|---:|---:|
| 4GiB greedy | 232.497 | 24.269 | 14.583 | 15.94x | 18 | 182 |
| 4GiB beam 5 | 1173.025 | 106.095 | 81.018 | 14.48x | 18 | 204 |
| 8GiB greedy | 243.894 | 29.510 | 16.791 | 14.53x | 18 | 95 |
| 8GiB beam 5 | 1203.667 | 150.389 | 111.633 | 10.78x | 18 | 187 |

At 8GiB beam 5, all 17144 candidate starts, 7795 accepted, full validation calls 17146 -> 2, full state construction 7795 -> 90; stream peak 906.3 KiB vs original 1270.9 and retained 6145.2 KiB. Stream lower peak Python allocations than original for both beam cases but higher for both greedy cases (4GiB 151.6 -> 845.9 KiB; 8GiB 214.2 -> 836.9 KiB). Source static choice table contributes extra allocation; no profiler isolates all components. Peak Python allocations not process RAM.

Note beam makespans are worse than greedy here. This is not a regression from specialization: the original beam has the exact same output, ranks completion value/count/credits and lexical JSON tie, not earliest finishing. Do not report as schedule optimality or change the objective in a speed comparison. Separate planner design question: choose project-appropriate objective and test plan quality against independent exact/bounded reference. Current replay excludes multi-account budgets, frozen completed stages, outage, replan, one-time credit expiry, setup/transfer, reviewer independence, artifact persistence, actual production gates. These are not encoded by the one-mode adaptation. No language selection.

## Next

The result extends equivalence and performance evidence to preserved project-derived dependency structure with a larger horizon, not real measured project execution. Next source-backed planning requirements should prioritize actual current execution capabilities, artifact/authority boundaries and explicit objective selection. For reconciliation, qualify adaptive bulk fallback on mixed-density histories before any adoption. Retain no cache for cheap admission predicates; no production authority from diagnostic state. Scope/receipt authentication, paid funding and independent review remain open.
