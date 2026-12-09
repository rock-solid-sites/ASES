# Explicit advisory objectives — result and specification crosswalk

2026-12-09, ASES-39/WNASES-61, ASES-25. Frozen plan 7a073887d3fd1ac92b9145864b7a0d393cdcf2d7; executed source 267da1f846c40b7e3e03847aa7031de309008e13. [CI 48303849422](https://github.com/rock-solid-sites/ASES/actions/runs/48303849422) success 12:39:28–12:39:46 UTC, Python 3.14.4. Initial workflow registration 404 resolved. Evidence extraction initially counted one command echo as an assertion; corrected filter, no CI or implementation change. No new engine, actual dispatch, billing, language choice or production changes.

## Source reconciliation

Sources: docs/research/Resource Solver Specification Reconciliation 2026-11-02.md (sections 1/5, D01/D03/D07/D13); Independent Feasibility Gate Requirements 2026-11-01.md (A–J); Provider Funding Liability and Language Policy Correction 2026-11-01.md; Heterogeneous Synthetic Scheduler Comparison 2026-11-01.md; Resource Solver Project-Derived Benchmark Corpus 2026-11-01.md.

| Obligation | Boundary |
| --- | --- |
| Required stages, dependency, capability, memory/storage, genuine concurrency, data/secret policy, frozen/running work and hard deadlines | Hard feasibility, not points exchangeable for a better objective. Shared CPU slowdown requires separate predictive model. |
| Account/meter/period/unit, funding authority, reserves, cap, currency, expiry, overage | Hard funding constraints. Independently verify liability and entitlement; do not sum non-fungible allowances or substitute cash for authority. |
| Time, on-time value, optional work, scarce authorized allowance, marginal cash, churn, robustness | Explicit project preferences over feasible candidates; separate quantities and units. No universal weighting selected. |
| Planner overhead, setup/transfer, allocation, runtime uncertainty | Measure planner costs separately; model actual execution effects only where sourced. |
| Acceptance | Bind graph/snapshot/policy/estimate/objective revisions, recompute independently. Incomplete required set -> no accepted complete candidate, not proof no solution exists. |
| Runtime admission/accounting | Recheck actual facts, reserve and acknowledge before launch; actual usage/liability independent of predicted plan. No diagnostic authority cache. |

Existing portfolio v2 only models a subset. Prior scalarized makespan+charge score is synthetic, not approved exchange rate. Required-stage completion is a final assessment in this experiment, not complete required-task-aware search; beam can miss feasible plans.

## Executed comparison

Same delayed-streaming search, feasibility, width; all profiles prioritize on-time value and count. Legacy then credits then JSON tie; completion-time then makespan/credits/JSON; allowance-first then credits/makespan/JSON. Unknown profile refused. Three one-task exhaustive cases (23,1,13 feasible optional plans) match exact ranked result for all nine profile-instance pairs. Three genuine red variants failed expected assertions (omitted makespan, omitted required assessment, swapped allowance priority). Tradeoff fixture time selects cloud duration 1 / symbolic credits 2; legacy/allowance local duration 3 / zero credits. Impossible required task produces no-complete-candidate. No larger exact proof, financial interpretation or chosen production default.

TripN D-tier graph/S-tier resource envelope unchanged; 18 stages, horizon 210, local symbolic zero-credit mode, all required. Exact legacy trace and final plan parity against original beam; all profiles place 18/18, pass original validator and independent per-tick precedence/capacity. No real historical execution claim.

| Capacity | Greedy | Legacy beam | Completion-time beam | Allowance-first beam |
| --- | ---: | ---: | ---: | ---: |
| 4 GiB | 182 | 204 | 182 | 182 |
| 8 GiB | 95 | 187 | 95 | 95 |

Makespan 10.8% and 49.2% lower than legacy, matches greedy. Both new profiles equal because zero credits. Seven sequential repeats/profile, 42 timings, not interleaved. Median legacy/ time / allowance 72.795/113.553/114.209ms (4GiB); 98.165/151.829/152.911ms (8GiB). Changed objective changes exploration: no computational speedup claim. No allocation/RSS, multi-account real funding, frozen/replan, outage, artifact or trust semantics. No optimality beyond tiny exhaustive cases.

Next: qualify required-set-aware search and multiple nondominated candidates on bounded multi-task cases with competing deadlines/modes/budgets/frozen stages, reuse existing exact references. Project-specific priorities remain explicit and undecided. Independent reviewers, real receipt/auth/funding remain outstanding.
