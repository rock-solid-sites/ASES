# Compact typed comparison — second measured result

2026-12-09. Frozen plan f651477, executed source 0c4c16c7b1ebb1320018a21b7774298c9f6340b9. [Public CI 48229912872](https://github.com/rock-solid-sites/ASES/actions/runs/48229912872) success 04:37:49–04:38:44 UTC, GHC 9.14.1 -O2. Four arms in one runner (generic full/incremental, compact full/incremental), 15 workload groups, 7 repeats each, cyclic order, 420 raw measurements; no VPS compilation or provider spend/inference. Local status-watch timeout did not cancel CI. Build passed with unused-import/name-shadowing/partial-head warnings; checkout Node deprecation warning retained. No new external dependencies. Original Haskell specification unchanged. Field comparisons are typed, dependency masks derived from existing interpretation, field mapping coverage checked, compact answer masks. The compact implementation still traverses all members/field comparisons/rules to determine dirty work; not a source-driven delta stream. The compact full control uses same compiled masks and result assembly. Generic full is also retained and was faster than compact full in all measured groups.

25 deterministic steps matched independent expected diagnostic maps and exact work counts; all 4 mutation variants failed at expected steps (amount-only, expiry, provenance, removed member). Generated history parity with full and plain oracle checked before timing. Timed counts identical between generic and compact full, and between incremental variants. No measurement of actual external provenance validity; not production authority.

## Measured costs (median elapsed ms per history)

| Meters | History | Generic full | Generic incremental | Compact full | Compact incremental |
|---:|---|---:|---:|---:|---:|
| 3 | unchanged | 0.2244 | 4.6596 | 0.2899 | 1.3295 |
| 3 | sparse | 0.2417 | 4.9334 | 0.3207 | 1.4182 |
| 30 | sparse | 3.2800 | 49.0542 | 4.1288 | 8.3436 |
| 300 | sparse | 17.0698 | 232.1963 | 20.3392 | 35.1061 |
| 300 | clock | 17.1294 | 238.7992 | 20.5466 | 36.2890 |
| 300 | dense | 17.8341 | 281.2121 | 21.0325 | 37.6597 |
| 300 | global | 16.3698 | 42.8955 | 19.6640 | 26.7023 |

At 300 meters sparse: 330000 full logical rule invocations versus 3349 incremental (98.99% fewer), compact incremental 6.61x faster than generic incremental, but 2.06x slower than best full. Compact incremental loses to compact full in all 15 groups (1.36–4.64x slower); loses to best full in all 15 (1.63–5.93x slower). Smaller fixed-cost predicates and cache/delta/output overhead dominate; one run cannot isolate individual cost components. Counts are logical invocations, not CPU instructions. Raw CSV and complete summary retained. No allocations/RSS/cold-start/I/O data; diagnostic output forced through score (full exact parity outside measured path), no guarantee against every compiler sharing optimization; identical synthetic histories and per-arm semantically irrelevant context tags. No extrapolation to expensive planning or source acquisition.

## Decision and research implication

Do not add a runtime dependency cache for these eligibility predicates on current evidence. Full evaluation is simpler and faster. Retain derived dependency metadata for explanation, impact analysis, test/regeneration selection, and a later investigation of *expensive upstream computation*: source acquisition, join/reconciliation projections and plan search. Do not confuse implementation specialization with mandatory incremental execution. Future workload must contain real changed-source evidence and independently validated completeness, with event/revision-based invalidation and exact output parity. Count all costs, including metadata and delta production; use optimized full and existing native SQL paths as controls. No synthetic expensive predicate padding. Separate construction-time generation and maintenance-time dependency selection from runtime caching. Never reuse cached launch authorization. No language or production change. Original 792-case Haskell qualification and 74-test transaction/scope evidence remain prior evidence, not rerun here.
