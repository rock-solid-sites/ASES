# Resource Solver integration checkpoint — 2026-12-19

Status: source recovery and comparison; deferred integration, not production acceptance. Operator direction: a read-only console usage view is sufficient now. Preserve complex work for later integration; do not build a new ledger or repeat existing research. Main is the eventual canonical destination, not a criterion for selecting implementation quality. No runtime change, inference, new experiment or deployment authorized by this checkpoint.

## Governing sources and lineage

Read first: [original specification](../../../docs/research/Resource%20Solver%20Specification%20Reconciliation%202026-11-02.md), [December 9 R01–R12/C01–C18/D01–D14 reconciliation](../checkpoint-20261209/RECONCILIATION.md), [December 11 exact function map and A1–A11 packet](../functional-integration-20261211/PACKET.md). The earlier documents retain their authority and limitations. Do not redo their crosswalk.

| Source revision (ASES) | Tree / significance |
|---|---|
| aee1d21bf50c9d358247d5e10cd7472d93bd32ff | research/resource_control_v01; original Python SQLite mock-controlled slice, feature/resource-control-v01-2026-11-02 |
| 1fd05d896dde11f185610a4718c1245cfad1ffca | resource-control; early Rust gateway, feature/resource-control-runtime-2026-11-02 |
| ba0d97904e35d79aa76fbe9815c98537df1c29c3 | resource-control; November native supervisor, session client, property assurance; experiment/property-real-resource-control-20261119 |
| b1e91c2d1ca7d73e546d6b08c94c6c35719cc644 | resource-control; codex/resource-solver-functional-integration-a1-a11-20261213 |
| 4a076a735474ecaae3ad1f2edb0e86c755c395b8 | resource-control; research/resource-solver-authority-reconciliation-20261217 |
| 4f123bb8355b167e53c786a662b0097809ba9671 | resource-control; research/resource-solver-unlaunched-recovery-20261217 |
| 4ea021d0920a0cb9160de30ce8cf00190ed1ee79 | inspected main; live Mistral observer, no resource-control tree |

All six historical source objects were retrieved/read or tree-inspected in this session. Branches remain remote; no claim that all improvements are consolidated. Preserve branch-only code and evidence until selective consolidation onto main is verified. Do not merge entire old trees or delete refs prematurely.

## Existing durable architecture

Original Python README documents WAL/FULL SQLite, immutable server quotes, consumable vs concurrent buckets, atomic reservations, bounded tokens, separate mock-provider DB, uncertain-effect lookup, lifecycle/agent intervals, sticky accounting violations, overlap evidence, privileged corrections, ZIP evidence with per-file/archive SHA256, passive catalog monitor and loopback bearer-scoped API. Mock only. Generated histories: 80 multi-job + 50 overlap cases, not 130 unit tests. Workflow resource-control-v01.yml includes multiprocessing, SIGKILL and four mutations. Recover actual test receipts before claiming counts.

Rust November schema (Dec11 packet exact source map): meters, environments, jobs, claims, usage_events, provider_reports, events, archives. Balance = limit - guard - effective consumption - outstanding reservations; unknown report overlap conservatively counted twice for availability, not exact settlement. Reserve uses BEGIN IMMEDIATE, revision check, exact proposal replay. ACK revalidates. Launch intent grants one dispatch capability; replays observations only. Exit observation does not release; finalize closes. Uncertain effect retains claims. Scope via SO_PEERCRED and roles. Original limitations: single-account proposal, missing attempt/request/discovery fingerprints, gateway lacks public begin/observe launch, expiry/replay defects. December boundary patches address half-open TTL and launch-current checks. Do not assume old limitations persist in newer trees.

## Later changes and evidence

Actual git diff stats under resource-control: November ba0d979 to 4f123bb: 25 files, +2038/-117; Dec13 to 4a076a7: 8 files +104/-7; Dec13 to 4f123bb: 9 files +323/-17; 4a076a7 to 4f123bb: 4 files +219/-10. Latest recovery is strongest inspected candidate for launch lifecycle only, not selected overall. No ancestry proof from shallow fetches.

Dec13 candidate README and receipts at 4f123bb: research/resource-solver/functional-integration-20261211/{candidate/README.md,receipts/qualification.md,PAPERCLIPS-NOTES.md}. A1–A11 candidate uses synthetic A/B/C accounts and fake native adapter; route suitability distinct from reservability, fresh percentage-only can be suitable/unreservable. Recorded CI 49118341946 at 168227b330ca64b5f4df1c0dd9b853d4b07e9a89: control 49, boundary 9, access 3, functional 4, route 7, including Unix socket roundtrip. Earlier compile failures preserved. Not fresh verification of branch tips, no independent review in that candidate, no production promotion.

Dec17 recovery diff inspected: begin_launch_with_invocation adds optional 32 lowercase hex invocation bound to attempt; first grant records nonce, replays never grant. PermitNotDelivered checks exact first-granted invocation against durable intent, rejects mismatched proof. cancel_unlaunched uses immediate transaction, exact LaunchIdentity, rejects any launch ID or launch/effect event, only RESERVED/AUTHORIZED, exact cancelled replay, permits release after revocation without reauthorizing launch. Gateway orchestrator scope checks identity. This improves uncertain dispatch and cancellation races; trustworthiness of launcher proof and real consumer integration still require qualification. Do not equate nonce correlation with authenticated proof.

## Retained research on main

- reservation-boundary-20261208/{RESULTS.md,rust/RESULTS.md,rust/MULTI-ACCOUNT-CROSSWALK.md}: Python/Rust boundary corrections.
- specification-first-20261209/{DECOMPOSITION.md,haskell/RESULTS.md,transaction/RESULTS.md,scope/RESULTS.md}: typed eligibility, atomic multi-account and scoped receipts.
- specification-first-20261209/reconciliation/{RESULTS.md,INTEGRATION-PLAN.md,adaptive/RESULTS.md,affected/RESULTS.md}: bulk/affected/adaptive accounting. Dec9 checkpoint reports bulk ~9.87x synthetic, same-index ~8.48x, 60/60 isolated API regressions; sparse/dense tradeoffs; no production threshold chosen.
- specification-first-20261209/{incremental/COMPACT-RESULTS.md,planner/RESULTS.md,planner/delayed/RESULTS.md,planner/project-derived/RESULTS.md,planner/objectives/RESULTS.md,planner/frontier/RESULTS.md,planner/frontier/refinement/RESULTS.md}: advisory planner and oracle; defer further synthetic optimization. Cheap incremental rules negative result.
- allowance_admission_v2.py and snapshot_gate_v1.py: process-local RLock, revision/fingerprint checks, atomic in-memory claims, settle/release; explicitly research-only, no durable or distributed admission. Not replacement for Rust DB.

## Installed state and boundaries

VPS /opt/ases-resource-solver contains candidate_query.py, compute_candidates.py, inference_registry_v1.json, observed_reviewer_discovery.py, sandbox_observation.py, validator, observations. SOURCE.json declares admission_authority false, commit 9284f0801445073aad194ac5de2c774eb0ccfb01, candidate query discovery 2148682b36dd41c4e5724fa5d945cbf7780ee2ac, registry 7c75d37cb73d0f15fd03b56dc914ef8074898abb. /opt/ases-resource-observer has live observation and availability CLI. Only matching systemd units found were observer service/timer. Bounded searches under /opt/ases*, /srv, root local state and named DB patterns under /home,/var/lib,/opt found no controller DB. Not exhaustive; do not infer historical deployment never existed. Main lacks controller tree; installed Solver is advisory.

Observer owns evidence; Solver owns suitability and future reservation authority; Execution Engine owns attempt/effect/receipt lifecycle; workflow integration composes, not a competing scheduler. Falsework WNCHATWS-22 launch journal already has exact request/discovery fingerprints and uncertain dispatch semantics; WNCHATWS-35 composition, WNASES-65 solver, WNASES-63 observer. Cross-database atomicity not established. Unknown allowance is not zero; verified provider-enforced zero incremental cash exposure may permit separately authorized bounded attempt, not a fabricated balance. Funding/account/payer/product/meter/period/unit distinct. No paid fallback.

## Deferred integration acceptance checklist

1. Compare Python vs Rust accounting, overlap, corrections, sticky violations, archive/restore, consumable/concurrent semantics; inspect actual tests and lost functionality, not just recency.
2. Compare all later controller diffs and branch-only evidence; establish ancestry and coherent source selection, schema migrations and actual historical DB/service location. Preserve code/evidence on main selectively, without reverting newer observer changes.
3. Reconcile Dec9 R01–R12 and Dec11 A1–A11 against later exact source and CI; inspect authority/recovery qualification receipts and Dec18 handoff (reported 595724a94a753aabb49bb62a791b0db681774ae4, not verified here). Do not promote historical counts to current acceptance.
4. Bind normalized live provider observations to exact meter/account/funding/period and coverage; no timestamp-only inference of overlap. Verify consumer reads live evidence, not stale static registry. Distinguish suitability from reservability.
5. Integrate existing controller with Falsework attempt/receipt seam, exact grant scope and invocation correlation, recovery/cancel/settlement, bypass prevention, credential isolation and actual controlled effects. No duplicate ledger. Preserve uncertainty across crashes.
6. External CI regression and targeted missing discriminating tests; independent diverse-family review per ASES-7/13 and task-scoped admission per ASES-28. Verify off-host backup/restore and remote main before cleanup. Owner acceptance separate from technical completion.

## Immediate reduced scope (operator decision)

Read-only usage console using existing snapshots and on-demand refresh. Generalize Mistral adapter infrastructure, DeepSeek second reference, then incremental provider coverage. Display balance/consumption/reset/funding/freshness, distinguish exact/estimated/unknown and failed refresh; no new DB, scheduler, admission gateway or service. Existing observer timer and storage sufficient. Separate simplified implementation packet to follow; do not launch Nano from this checkpoint. Full controller consolidation deferred, not abandoned. No runtime change or new test executed in this checkpoint.
