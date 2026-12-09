# Adaptive diagnostic reconciliation — measured result

2026-12-09, ASES-39/WNASES-61, ASES-25. Frozen plan 4a5472d018b1f567fa49c783517f13683acd0b2b; executed fefe9d8878eb5da1b7aba09685900fc673070bf1. [CI 48303523723](https://github.com/rock-solid-sites/ASES/actions/runs/48303523723) success 12:37:33–12:40:46 UTC, Rust 1.100.1, SQLite 3.46.0, Cargo.lock SHA-256 6fa48a523ff3781e746c55645dcc2774eb73b08eb40bafe89b9649db51a7a11b. Same resolved lock as prior affected run. Initial registration 404 resolved. No runtime deployment, new ledger, provider access, authorization or paid runner.

Cold or error recovery uses exact previously qualified bulk SQL, seeding cache from the same typed rows. When initialized, dirty count >10% uses bulk, otherwise sparse; exact equality sparse. This is a frozen experimental heuristic, not a fitted production threshold. Current meter membership and revisions read within the same deferred transaction as all subsequent balance reads. New membership dirty, removed entries pruned, unknown revision rejected on both paths, cache cleared on any error. Freshness recomputed from retained Meter and requested time. Bulk seeds all entries; sparse uses original per-meter balance. Test-only connection-bound advisory projection, no cached admission.

Four new tests (branch/equality/membership/overflow/recovery, missing revision, empty, deterministic WAL writer interleave). A separate connection commits between revision scan and balance calculation; both bulk/sparse return old coherent snapshot and next read sees committed usage. No proof of all concurrent processes or crash/restore. Three behavioral red variants detected: discarded bulk cache, strict threshold boundary, skipped revision validation. 10/10 experimental bulk/affected/adaptive methods (4 new, 6 prior) plus 48/48 original control and 9/9 launch boundary = 67 passing methods, benchmark separate. Original regression paths do not exercise actual production trigger installation. Previous affected mutant controls not rerun. No REPLACE/schema/metadata tamper/restore qualification.

## Complete histories

12 workloads (3/30/300 meters, 15 historical jobs per meter, 30 snapshots, four fixed density patterns), 4 arms, 7 cyclic-order repeats, 336 measurements. Same added usage and claims indexes in all arms. Fixture/index/trigger construction excluded; write transactions, commits, version scan, full vector assembly, cold path included. Separate full-vector per-step parity and independently specified branch/work counts in adaptive and affected histories, final exact output parity every timed run. No RSS, storage/tombstone growth, actual workload frequency or cold-open cost.

| Meters | Pattern | Bulk ms | Bulk + triggers ms | Affected ms | Adaptive ms |
| ---: | --- | ---: | ---: | ---: | ---: |
|3|alternating|21.633|22.779|16.984|20.670|
|3|bursts|15.740|16.242|6.852|9.983|
|3|dense|22.090|22.885|20.362|21.443|
|3|ramp|13.137|13.595|4.223|5.468|
|30|alternating|49.160|53.317|60.246|40.380|
|30|bursts|37.338|37.963|16.017|12.372|
|30|dense|56.802|62.341|106.169|65.450|
|30|ramp|41.268|45.709|32.016|28.955|
|300|alternating|378.719|407.495|496.860|257.879|
|300|bursts|311.463|319.240|108.145|60.688|
|300|dense|459.285|513.538|989.955|533.414|
|300|ramp|330.398|342.543|251.226|227.954|

Adaptive beats both fixed paths in mixed 30/300-meter histories (6/6), loses to affected-only for all 3-meter cases, loses to plain bulk for dense 30/300 (15.2%/16.1% slower). Overall faster than plain bulk 10/12, faster than affected 8/12; not universally best. At 300 meters bursts 5.13x faster vs bulk; alternating 1.47x; ramp 1.45x. Dense fallback improves over affected-only by 1.86x but adds metadata cost over plain bulk. Burst recalculations 909 vs 9000 full, three bulk snapshots. Ramp recalculates 4944 vs affected-only 2298, yet faster because set-oriented work cheaper at density. CPU timings retained. No retuning of frozen threshold, no inference of actual provider savings.

Next: establish actual expected change distributions and workload scale before selecting threshold or revision tracking. Qualify backup/restore, concurrent writers, implicit REPLACE and migration semantics, tombstone/memory costs; consider no tracking for low-scale/dense use. Keep bulk authoritative control and dispatch-time independent gate. No production change.
