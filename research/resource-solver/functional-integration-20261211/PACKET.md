# Resource Solver functional integration packet (2026-12-11)

**Status:** PACKET ONLY. Source classification, integration slice and test design. No runtime code was changed, no experiment was dispatched, no build/test/install was run, and no independent review has been performed.

**Owners:** Resource Solver ASES-39 / WNASES-61; operation/route ASES-20 / WNASES-17; provider observation ASES-38; experiment admission ASES-28. Consumer: Falsework (CHATWS-2). This packet is builder output for a later different-family auditor; it is not acceptance.

**Governing operator decision (2026-12-09):** optimization is deferred until the Resource Solver module actually works. Functional acceptance and consumer integration take precedence. No optimization rerun, language comparison, broad inventory sweep, production promotion, mandatory Solver dependency or new gateway is in scope.

**Host constraint:** this packet was produced on an orchestration-only VPS. No Rust/Python/Go build, test, install or provider call was executed here. CI evidence cited below is existing external CI evidence, not a re-run.

---

## 0. Sources actually read, and reading limits

| Source | Revision used | How read |
|---|---|---|
| `ases-solver` (this repo) | `ac42305c3a29e790eb7ffa6443cf30c783c8b3bd` (`main`, branch `research/solver-functional-packet-20261211`) | working tree |
| `resource-control` Rust reference | ASES `ba0d97904e35d79aa76fbe9815c98537df1c29c3` (2026-11-19) | read-only `git archive` to `/tmp/opencode/rc-pin`; **no build** |
| Python control reference | ASES `aee1d21bf50c9d358247d5e10cd7472d93bd32ff` | read-only `git archive` to `/tmp/opencode/py-pin`; **no execution** |
| Falsework execution seam | chats `d389a44d8dfca1d179282386c1daceb45b83fc51` (pinned audited revision, 2026-12-11); current chats main `3a233318fd03c2460b99fd2fe7ba3e78156d339d` | working tree; `git diff --stat d389a44...3a23331 -- tools/falsework/execution` is empty |
| Prior Solver checkpoint/adjudication | `research/resource-solver/checkpoint-20261209/` | working tree |
| Transaction/scope experiments | `research/resource-solver/specification-first-20261209/` | working tree |
| WNASES-61 S1 invariants | summary supplied in the task context | **not read directly**; Projektor is not callable from this session |
| Supporting-systems runbook lane 2 | referenced in the task context | **not in this repository**; quoted only as task authority, not interpreted beyond its stated scope |

**Important source fact:** in this checkout the `resource-control/` tree is *not* present at `ac42305`; it exists at the pinned reference `ba0d979`, which is available in the local object store (fetched by earlier runs) but is not an ancestor of `ac42305` in this shallow clone. The paths and line ranges below are therefore the **pinned reference revision**, not an installed copy. No installed-copy parity was checked.

The S1 invariant summary used for the design is: mixed-account identity/all-or-nothing; unknown is never zero/capacity; one dispatch intent per `(job, launch_id)` with replay pending/running and post-intent crash unknown reconciled by inspect; revocation/price/entitlement change after ACK retains reservation and refuses launch; exit evidence holds, finalize releases, overrun is deficit, reconcile never claims settlement.

---

## 1. Exact current source map

### 1.1 ASES `resource-control` Rust (pin `ba0d979`)

Paths are relative to `resource-control/` at the pin.

#### Authorization and caller boundary

| Function | Path:lines | Current fact |
|---|---|---|
| OS peer identity | `src/bin/resource-gateway.rs:19-32` | Caller UID comes from Linux `SO_PEERCRED`, never request JSON. |
| Grant / Policy types | `src/access.rs:7-20` | Grant = `uid, role, accounts[], projects[]`; Policy = administrators + callers. |
| Unique grant lookup | `src/access.rs:22-33` | Exactly one caller grant per UID; roles `orchestrator`, `collector`, `viewer`. |
| Operation authorization | `src/access.rs:34-106` | Role allowlist (39-47); quote/reserve scoped from proposal account/project (49-55); job/ack/launch_mock/timeline/finalize/lifecycle from job proposal (56-63); events (64-72); observe_usage (73-89); provider_report meter owner (90-97); final account/project grant check (100-104). |
| Result filtering | `src/access.rs:107-123` | Only `snapshot`/`reconcile` are filtered; deficits/stale meters are cleared for non-admin. |
| Gateway request handling | `src/bin/resource-gateway.rs:61-96` | peer UID (65) → open Store (70) → `Policy::authorize` (71) → local ops require admin (73-81) → otherwise spawn controller subprocess (83-92) → filter result (92). |
| Local operations | `src/bin/resource-gateway.rs:48-60` | `local_launch/poll/stop/stop_graceful/resume/finalize`; `local_launch` calls `LocalSupervisor::launch` (52). |

**Key absence:** the controller request surface has no `begin_launch`, `observe_launch` or `observe_launch_exit` operation (`src/main.rs:9-40`). The orchestrator allowlist (`access.rs:40-41`) has no `begin_launch`; collector/viewer allowlists (42-45) have no launch-observation operations. The only path that calls `begin_launch` is the admin-only local supervisor (`local.rs:152-166`). The gateway is therefore not currently a functional permit path for Falsework.

#### Catalog, account, meter and environment identity

| Function | Path:lines | Current fact |
|---|---|---|
| Account type/validation/freshness | `src/catalog.rs:11-41` | Owner, provider, payer, registration/credential/entitlement status, allowed projects, observation TTL. |
| Register account | `src/catalog.rs:93-110` | Mutates catalog; bumps global revision. |
| Meter identity/validation | `src/lib.rs:66-119` | id, account, provider, product, period, unit, limit, guard, TTL, price/currency/chargeable. Chargeable requires nonzero price and currency. |
| Meter freshness | `src/lib.rs:120-123` | Inclusive TTL at pin (`<=`); corrected to half-open by the qualified launch-boundary patch. |
| Meter forecast coverage | `src/lib.rs:124-129` | Period window must cover `at + estimated_wall_seconds`. |
| Environment type/freshness | `src/lib.rs:131-157` | Environment has its own account/provider/slots/TTL. |
| Proposal and Claim | `src/lib.rs:158-197` | `job_id, account_id, project_id, environment_id, estimated_wall_seconds, claims[], paid caps, forecast_context`. **No attempt ID, request fingerprint or discovery fingerprint.** |
| Balance | `src/lib.rs:198-213` | Meter-scoped balance projection. |
| Launch result types | `src/lib.rs:231-293` | `LaunchDispatch` is non-cloneable/non-serializable; `BeginLaunchResult` has DispatchGranted/PendingObservation/RunningObservation; process/exit observation types. |
| Resume view | `src/lib.rs:338-356` | Read-only projection; present liveness always UNKNOWN; deliberately not accepted as authority. |

#### Reservation and acknowledgement

| Function | Path:lines | Current fact |
|---|---|---|
| Schema | `src/lib.rs:372-432` | Existing tables: `meters`, `environments`, `jobs` (390-399), `claims` (400-405), `usage_events` (406-410), `provider_reports` (411-416), `events` (419-422), `archives` (423-427). |
| Meter/env lookup | `src/lib.rs:476-485` | Exact meter/environment by ID. |
| Balance calculation | `src/lib.rs:486-531` | Local usage + provider report with watermark; unknown coverage is `reported + local` (497-506); active reservations from non-CLOSED/EXPIRED jobs (507-518); headroom = limit − guard − effective − reserved (519-523). |
| Proposal validation | `src/lib.rs:543-595` | Account status/freshness/project grant (545-556); environment account/provider match (557-561); slots (562-566); **each meter must have `m.account == p.account_id` and same provider (568-570)**; meter freshness/forecast (571-576); available ≥ claim (577-582); chargeable price/currency cap (583-593). |
| Quote | `src/lib.rs:596-605` | Advisory only; returns eligibility and catalog revision. |
| Reserve | `src/lib.rs:611-637` | `BEGIN IMMEDIATE`; stale revision refused (613-614); exact replay by canonical proposal (615-623); validates, inserts job `RESERVED` + claims + `RESERVED` event (624-635). |
| Acknowledge | `src/lib.rs:638-674` | Replay branch includes `CLOSED` and returns literal `AUTHORIZED_REPLAY` (646-648); state must be RESERVED (649); revision (650-652); inclusive expiry at pin (653); meter freshness/balance (654-663); environment freshness (664-668); writes `AUTHORIZED` + ack event (669-671). |

#### Launch, intent, observation and one-use permit

| Function | Path:lines | Current fact |
|---|---|---|
| Launch-current revalidation | `src/lib.rs:676-705` | Catalog revision equality (677-678); account status/freshness/project (679-687); environment account/provider/freshness (688-691); per-claim meter account/provider/freshness/forecast and nonnegative available (692-703). |
| Durable intent lookup | `src/lib.rs:707-715` | Event ID `launch-intent:{job}`; only matches `launch_id`. |
| Started-process evidence | `src/lib.rs:717-734` | Exact launch ID, process identity, nonzero PID/token. |
| Exit observation lookup | `src/lib.rs:736-759` | Exact launch ID; exit process must equal started process. |
| Exit validation | `src/lib.rs:761-771` | PID nonzero, exit code 0–255, signal 1–64. |
| **Begin launch / one-use permit** | `src/lib.rs:776-810` | `BEGIN IMMEDIATE`; LAUNCHING replay requires same launch ID + durable intent (784-789); RUNNING replay (790-795); AUTHORIZED only (796-798); ack present (799); inclusive expiry at pin (800-801); expected catalog (802); launch-current validation (804); state → LAUNCHING, `LAUNCH_INTENT` event with launch ID/catalog/dispatch_granted (805-807); returns `DispatchGranted` exactly once. |
| Observe launch | `src/lib.rs:814-863` | Requires durable intent and matching launch identity; Started → RUNNING; DefinitelyNotCreated → CLOSED failed; exact replay idempotent; conflicting observation refused. |
| Observe launch exit | `src/lib.rs:868-902` | Requires durable intent, matching started process, RUNNING; records exit evidence only; does **not** finalize or release. |
| Mock launch | `src/lib.rs:905-937` | Idempotent mock only; duplicate ad-hoc validation rather than shared launch-current (corrected by patch). |

#### Usage, provider reports, finalization, reconciliation

| Function | Path:lines | Current fact |
|---|---|---|
| Usage observation | `src/lib.rs:938-968` | Positive delta; exact replay by `(job,meter,amount,at,source)`; same ID/different payload refused; **job-attributed usage refused when meter account ≠ proposal account (945-951)**. |
| Provider report | `src/lib.rs:969-1000` | Cumulative per meter, optional watermark, no future coverage, exact replay, stale/decreasing report refused. |
| Finalize | `src/lib.rs:1001-1061` | Rejects LAUNCHING (1011-1013); CLOSED exact replay (1014-1017); allowed states (1018-1026); intent-backed RUNNING requires observed exit (1043-1045); mock profile checked (1046-1055); state CLOSED + event (1057-1058). Release is by state exclusion from `balance`, not by deleting claims. |
| Expiry | `src/lib.rs:1062-1073` | RESERVED/AUTHORIZED past expiry → EXPIRED; exclusive comparison at pin (corrected by patch). |
| Job projection | `src/lib.rs:1074-1092` | Proposal, state, ack, launch, outcome, per-meter reserved/observed/overrun/unspent. |
| Resume view | `src/lib.rs:1097-1324` | Bounded read-only interpretation of state and finite launch events; LAUNCHING → ObserveOrReconcileLaunch (1225-1233); RUNNING requires matching start (1234-1256); CLOSED requires exit for intent profiles (1257-1283). |
| Event log / lifecycle / timeline | `src/lib.rs:1326-1407` | Append-only events; matched intervals only; unmatched stays anomaly/unknown. |
| **Reconcile** | `src/lib.rs:1408-1416` | Returns balances, deficits, stale meters and literal `"settlement":"NOT_ESTABLISHED_BY_LOCAL_LEDGER"`. It never claims settlement. |

#### Local adapter and archive

| Function | Path:lines | Current fact |
|---|---|---|
| Local profile scope | `src/local.rs:142-150` | Proposal account/project/environment must match trusted local profile. |
| Local launch | `src/local.rs:152-166` | `begin_launch`; DispatchGranted → spawn; Pending/Running → poll (observation only). |
| Spawn | `src/local.rs:167-205` | Fixed program, cleared env, rlimits, no-new-privs; records Started if process identity readable; ambiguous spawn error after intent is preserved as error/unknown, never inferred absent. |
| Poll | `src/local.rs:206-225` | Refreshes identity, observes exit exactly, records exit evidence. |
| Local stop / graceful / resume / finalize | `src/local.rs:226-365` | Separate stop evidence, bounded grace, resume view, finalize. |
| Archive manifest / verify / export | `src/archive.rs:13-23`, `38-53`, `57-111` | Local gzip JSONL export; digest and record-count read-back; manifest explicitly `local_recovery_verified: true`, `offsite_recovery_verified: false`. |

#### CLI request surface

`src/main.rs:9-40` defines the controller request enum: register account/meter/catalog/environment, snapshot, quote, reserve, acknowledge, `launch_mock`, observe usage/provider/lifecycle, timeline, finalize, expire, job, events, reconcile, export/verify archive. Dispatch is `src/main.rs:65-113`. There is no `begin_launch`, `observe_launch`, `observe_launch_exit` or settlement request. `src/main.rs:64` fixes the clock: the client cannot choose admission time.

### 1.2 Python allowance reference (this repo, `ac42305`)

| File | Lines | Structure |
|---|---|---|
| `research/resource-solver/allowance_ledger_v1.py` | 1-73 | `Bucket(account,provider,product,period,unit)` 5-11; `Claim(bucket,amount)` 13-16; `Ledger` 18-73: snapshot 34-36, all-or-nothing `admit` 38-62 (stale version 41-42, duplicate plan 43-44, claim/unit checks 45-53, capacity 54-57, commit 58-61), `release` 64-73. Process-local `Lock`, explicitly not durable (line 1). |
| `research/resource-solver/allowance_admission_v2.py` | 1-147 | Same Bucket/Claim 10-21; `plan_claims` 23-54 (explicit allowance identity, no implicit unit conversion, zero-charge cannot claim allowance 41-44); `Ledger` 56-136 with reserve/spend split: snapshot 75-79, `admit` 81-103, irreversible `settle` 105-125 (settlement cannot exceed reservation 117-118), `release` 127-136; `admit_plan` 138-147. |

The reference's semantics match the Rust claims/balance intent, but its lock is process-local and it is not a durable authority. It is a semantic reference, not an alternative runtime.

### 1.3 Python control reference at pin `aee1d21` (supporting prior design)

`research/resource_control_v01/control.py` (668 lines) already demonstrates the attempt-bound permit pattern the Rust reference lacks:

| Function | Lines | Fact |
|---|---|---|
| `quote` | 243-270 | Quote stores exact snapshot digest and claims. |
| `reserve` | 272-318 | Requires `attempt_id`; rejects duplicate job **or attempt** (282-283); binds quote account/payload/revision/snapshot (284-302); all-or-nothing capacity and claims (303-315). |
| `expire_unlaunched` | 320-339 | Only never-launched states; explicit release. |
| `acknowledge` | 341-356 | One-use token hash, snapshot digest, auth expiry ≤ reservation expiry. |
| `launch_prepare` | 358-370 | AUTHORIZED → LAUNCH_PENDING, emits exact `attempt_id`. |
| `launch_confirm` | 372-382 | Exact external ID; replay safe. |
| `observe` | 384-409 | Append-only meter observation. |
| `finalize` | 446-481 | Stop evidence required for RUNNING/INTERRUPTED; overruns recorded and bucket frozen; reserved released. |
| `provider_report` | 483-513 | Coverage evidence; stale reports not applied; duplicates exact. |
| `unresolved_launches` | 597-599 | LAUNCH_PENDING list by attempt. |
| `reconcile_bucket` | 601-610 | Difference/overlap/unattributed possibility; no settlement claim. |
| `MockLauncher` | 613-645 | External effect idempotent by attempt ID; repeated attempt returns same external ID. |
| `run_mock` / `recover_mock` | 648-667 | Crash after external effect leaves LAUNCH_PENDING; recovery queries by attempt and confirms, never blindly creates a second external job. |

This is direct prior art for "post-intent crash unknown reconciled by inspect", but it is a Python reference, not the current Rust gateway.

### 1.4 Falsework consumer seam (chats `d389a44`, pinned audited revision; current main `3a23331`)

`d389a44` is the last revision that changed the cited execution paths, and it is an ancestor of current chats main `3a23331`. `git diff --stat d389a44...3a23331 -- tools/falsework/execution` produced no output (no changes in these paths); line ranges below are from the pinned audited revision and therefore apply to current main as well.

| Function | Path:lines | Current fact |
|---|---|---|
| Limit | `tools/falsework/execution/launch.py:32-49` | Dimension, value, provenance, prevents/recovery/scope; six limit dimensions. |
| LaunchRequest | `launch.py:52-85` | `attempt_id`, `agent_session`, `action`, 5-tuple `route` (harness, provider, account/endpoint, environment, worktree), `model`, `effort`, `permissions`, `repository`, `source` (40-hex), `packet_sha256` (64-hex), `destination`, `limits`, optional `native_session`; fingerprint 68-70; validation 72-85. |
| Discovery | `launch.py:88-114` | Exact route/model/variants/permissions/source/ready/evidence/repository/checked_at/enforced limits; `matches` refuses mismatch (106-114). |
| Authorization | `launch.py:117-124` | `allowed`, `authority_ref`, `funding_ref`, **`request_fingerprint`**, **`discovery_fingerprint`**, limits. |
| Native admission / observation | `launch.py:127-145` | Exact attempt ID, native ID/turn, optional receipt; observation state/terminal/complete/report/partial/attempt/turn/evidence. |
| Authority / Native protocols | `launch.py:148-155` | Injected interfaces; no Solver implementation here. |
| Journal schema | `launch.py:169-223` | `launch_attempts` (181-186), one active attempt per session (187-188), unique native turn per route (189-190), admissions (191-194), observations (195-198); schema versions 0-4 and later publication tables. |
| Recovery view | `launch.py:232-279` | Read-only: blocked/reconcile_existing/inspect_existing/none; `automatic_resume:false`, `authorized:false`; never resumes or replays. |
| Prepare dispatch | `launch.py:281-337` | Validates request; existing attempt must match canonical request and optional native reservation; fresh discovery in the actual route (302-310); authority bound to exact request + discovery fingerprints and limits (311-314); **claims locally under `BEGIN IMMEDIATE` before any external mutation** (315-336); continuation bound to latest reconciled attempt on same route (326-331). |
| Dispatch | `launch.py:339-358` | Claim, then `native.start`; failure after claim → state `unknown` (348-352); lost ack → `unknown` (353-358); returns retained row. |
| Acknowledge dispatch | `launch.py:360-390` | Records independently observed admission; exact request claim; immutable receipt; never creates the native effect. |
| Inspect | `launch.py:392-449` | Exact attempt identity; timeout/connection keeps evidence and sets unknown (401-413); native identity mismatch → unknown (414-419); terminal requires inner terminal, success requires complete nonempty report (421-426); appends observation and updates state atomically (429-449). |
| Provider observation | `tools/falsework/execution/provider_observation.py:1-81` | Read-only typed envelope; phases include `unknown` (18); exact provider/native/assignment identity (19-45); scope format authorization false/automatic resume false (46-58); collect refuses foreign or authorizing reads and inconsistent phase (59-81). |
| Falsework tests | `tools/falsework/execution/test_launch.py:141-332` | Includes lost-ack reopen/reconcile (176-185), no second active attempt (186-190), partial vs terminal (191-201), wrong native identity (210-213), timeout no cancel/redispatch (214-219), silent/healthy unknown no second start (275-288), disconnection reopen unknown (289-304), transport timeout cases (305-324), read-only seam (325-330). Real-process observation controls 68-139 and 236-274. |
| Chats CI | `.github/workflows/falsework-execution-tests.yml` | `workflow_dispatch` plus push on one builder branch; ubuntu-latest; `python3 -m unittest discover -s tools/falsework/execution -p 'test_*.py'` (line 28); 10-minute timeout. |

**Key absence:** Falsework has exact request/discovery fingerprints and a durable attempt claim, but no Solver permit interface; `Authority` is only `authorize`. The Solver Rust reference has a one-use launch permit, but no attempt/request/discovery identity and no gateway operation exposing it. The two halves are complementary and currently unconnected.

### 1.5 Test-only Rust extensions (this repo, `ac42305`)

| Artifact | Path:lines | Fact |
|---|---|---|
| Composed transaction extension | `research/resource-solver/specification-first-20261209/transaction/composed_experiment.rs:1-111` | `cfg(test)` Store extension; trusted `exp_context/binding/caller/route/funding`; generated + handwritten predicates agree; held-reservation credit-back; native dispatch refused. Tests 112-248 include replay/reopen, missing caller, 15 source denials, exact expiry, capacity/competition, launch revalidation, mock-only receipt guard. |
| Scope/receipt extension | `research/resource-solver/specification-first-20261209/scope/scope_experiment.rs:1-127` | Full view requires every meter owner (29-41); attempt binding snapshot (43-65); exact attempt-bound receipt with envelope replay/conflict and external unassigned usage (67-127). |
| Generated SQL / installers | `.../transaction/composed-generated.sql`, `install_experiment.py`; `.../scope/install_scope.py` | Test-only SQL artifact and installation into the pinned crate. |
| Launch boundary comparison | `research/resource-solver/reservation-boundary-20261208/rust/launch_boundary_compare.rs:1-129` | Frozen red/green cases: TTL equality, reservation expiry, account expiry mock parity, shifted forecast, future observation, catalog shrink/price change, late debit, positive neighbor/replay, cross-account atomic refusal. |
| Launch boundary patch | `.../rust/launch-boundary.patch` | Corrects half-open freshness/expiry, shares launch-current validation with mock launch, half-open expiry in expire. Qualified separately; not applied to the pin in this packet. |

### 1.6 Revision summary

| Identity | Value |
|---|---|
| This repo HEAD / branch base | `ac42305c3a29e790eb7ffa6443cf30c783c8b3bd` |
| Rust reference pin | `ba0d97904e35d79aa76fbe9815c98537df1c29c3` |
| Python control pin | `aee1d21bf50c9d358247d5e10cd7472d93bd32ff` |
| Falsework pinned audited revision | `d389a44d8dfca1d179282386c1daceb45b83fc51` (ancestor of current chats main) |
| Falsework current chats main | `3a233318fd03c2460b99fd2fe7ba3e78156d339d` (no diff in `tools/falsework/execution` from the pinned revision) |
| Remote (ASES) | `https://github.com/rock-solid-sites/ASES.git` |

---

## 2. Gap classification

Classes:

- **A. Routine bounded engineering verification** — the requirement and shape are settled by the original specification, the 2026-12-09 operator decision and the adopted contracts/experiments; implementation reuses existing mechanisms, has an exact red control and a bounded envelope. The supporting-systems runbook lane 2 is stated in the task context to authorize this class. No new scientific question is opened.
- **B. Genuinely new experiment requiring ASES-28 owner admission** — a material unresolved design/semantic question whose answer is not settled by existing evidence; it needs necessity, exact plan, envelope, owner classification, applicable independent review and stop before dispatch.
- **C. Blocked on external authority/funding** — cannot be completed with local symbolic evidence; needs an actual account/credential/route, paid or subscription funding authority, a second host, or an owner-funded review.

A gap may have layers; each layer is classified separately rather than calling the whole gap "blocked" or "routine".

### 2.A Routine bounded engineering verification

| ID | Gap | Current source fact | Smallest discriminator |
|---|---|---|---|
| A1 | Apply already-qualified launch-boundary corrections | Inclusive TTL/expiry and mock-path asymmetry at `lib.rs:120-123,153-156,653,801,916,1064`; qualified patch and CI 48041080525 recorded in the checkpoint | Existing `launch_boundary_compare.rs`: four cases fail on baseline, pass after patch; five positive neighbors remain green; full `control` target green. |
| A2 | Bind exact attempt/request/discovery identity in Proposal and launch intent | `Proposal` has no such fields (`lib.rs:161-197`); `has_launch_intent` matches only launch ID (`707-715`); Falsework already has the exact values (`launch.py:52-124`) | One frozen Rust test: reserve with `(attempt A, request R, discovery D)`; `begin_launch` with A/R′/D refused, state AUTHORIZED, no `LAUNCH_INTENT`; exact identity grants once; replay returns PendingObservation and never a second DispatchGranted. Mutant: compare launch ID only → test fails. |
| A3 | Expose and scope launch operations through the gateway | No BeginLaunch/ObserveLaunch request variants (`main.rs:9-40`); no allowlist entries (`access.rs:40-45`); only admin local path calls begin (`local.rs:152-166`) | Gateway test: orchestrator UID gets one DispatchGranted for its own authorized job; unrelated job gets the same public denial; collector can observe exit for scoped job; admin local path behavior unchanged. Mutant: remove op from allowlist → denial test fails. |
| A4 | Preserve one-use/replay/crash semantics across the permit | Already implemented in `begin_launch` (`776-810`) and intent replay (`707-715`); tests `launch_intent_is_one_use_durable_and_observations_are_idempotent` (`tests/control.rs:278`), `independent_begin_launch_contenders_receive_one_dispatch_capability` (`366`), `restart_preserves_reservation_ack_and_single_launch_id` (`258`) | Crash after `LAUNCH_INTENT`: reopen; same `(job,launch)` returns PendingObservation; no second DispatchGranted; `observe_launch` Started/DefinitelyNotCreated reconciles; finalize refused while LAUNCHING. Mutant: re-enter AUTHORIZED after intent → second grant test fails. |
| A5 | Symbolic mixed-account admission using the existing composed/scope contracts, with full-view-all-owners and meter-scoped collector | Test-only composition `composed_experiment.rs:1-111` and scope `scope_experiment.rs:29-127`; release guard `lib.rs:568-570`; single-account access `access.rs:49-104` | A/B/C free-only meters (100,50,1000), claims (40,20,100) → (60,30,900) in the controlled path; missing B caller grant → all balances unchanged, no job/event; A-only viewer of A/B/C job denied entirely; B-only collector can submit B receipt but not read full job. Mutants: remove caller predicate or owner loop → corresponding test fails. |
| A6 | Attempt-bound cross-account attributed receipt while preserving unassigned actual debit | `observe_usage` refuses cross-account job attribution (`lib.rs:945-951`); receipt contract exists test-only (`scope_experiment.rs:67-127`) | B-only collector submits exact B receipt once (one usage event), replay returns USAGE_REPLAY; wrong attempt/envelope refused with unchanged state; unassigned external debit still recorded once. Mutants: remove attempt compare / envelope compare → tests fail. |
| A7 | Controlled revocation/price/entitlement change after ACK | Catalog revision and launch-current recheck (`lib.rs:676-705`); test-only grant revocation bumps revision manually (`composed_experiment.rs:226-229`) | After ACK: revoke B caller grant + bump revision, or change meter price, or mark entitlement inactive → `begin_launch` refused; job remains AUTHORIZED; claims/balances/event log unchanged; no `LAUNCH_INTENT`. Restore + new revision → exact launch succeeds. Mutant: skip revision equality → launch succeeds and test fails. |
| A8 | Unknown-never-zero/capacity interpretation across the seam | Unknown report branch `lib.rs:497-506`; provider phases include unknown (`provider_observation.py:18,59-81`); Falsework unknown states `launch.py:232-279,339-358`; existing `unknown_report_coverage_is_conservative_not_zero` (`tests/control.rs:435`) | Report `used=15`, no watermark, local `10` → effective 25 and available `limit−25`; assert neither 0 nor `limit−15`. Unknown observation phase → hold, no launch. Valid neighbor with known nonchargeable route still obeys current inference rule. Mutant: unknown → 0 → test fails. |
| A9 | Settlement invariants without inventing settlement | `finalize` releases by CLOSED exclusion (`1001-1061`, `507-510`); `job` reports overrun (`1084-1088`); `reconcile` literal NOT_ESTABLISHED (`1408-1416`); provider reports separate (`969-1000`) | Finalize an overrun job: reserved released, effective consumed retained, deficit reported; reconcile output contains exact NOT_ESTABLISHED string. Mutant: emit "settled" or erase usage on finalize → exact-output/balance test fails. Do not infer settlement from provider report equality. |
| A10 | Local archive/restore of a composed job | `archive.rs:57-111` exports job/events/usage and verifies read-back; `tests/control.rs:506` archive roundtrip/corruption | Export A/B/C job; verify digest and record count; reopen DB and verify exact job/claims/usage; corrupt one byte → refused. Offsite remains C. |
| A11 | Optional Falsework permit adapter without a mandatory Solver dependency | `Authority` only authorizes (`launch.py:148-149`); dispatch claims then starts (`339-358`); recovery is read-only (`232-279`); Python prior art `control.py:648-667` | Fake permit in `test_launch.py`: consume once; lost ack → unknown; second dispatch of identical request does not call `native.start` again; fingerprint mismatch refuses before start; path without permit still launches (optional). No cross-database atomicity is asserted. Mutant: remove permit check → double-start test fails. |

**Why each A item is routine:** A1 is a reproduced defect with a qualified correction; A2 extends an existing typed payload and its existing replay/state checks; A3 is policy wiring for operations that already exist in the library; A4 is testing an already-implemented state machine; A5–A6 reuse contracts already executed in the composed/scope experiments (the only remaining condition is owner acceptance of the contract, not a new scientific question); A7 uses the existing catalog-revision invalidation with controlled fixtures; A8 asserts existing balance/unknown semantics; A9 asserts existing finalize/reconcile output without defining settlement; A10 is existing local archive behavior; A11 adds an injected optional protocol with a fake, no new dependency. None requires a new theory, provider, funding or production authority.

### 2.B Genuinely new experiment requiring ASES-28 owner admission

| ID | Gap | Why it is not routine | Smallest discriminator |
|---|---|---|---|
| B1 | Partial/redacted multi-account disclosure model beyond full-view-all-owners or meter-scoped collector | Changes authority and non-disclosure semantics; existing scope evidence only covers full view and meter-scoped receipt; a new projection needs its own evidence and review | One frozen job A/B/C with A-only, B-only and partial viewers; exact expected projection or denial; negative test that no foreign balance/event bytes appear. Admit only after owner registers necessity/envelope. |
| B2 | True atomic permit consumption together with the Falsework journal claim (cross-database transaction) | Two independent SQLite authorities cannot be made atomic without a new distributed protocol/coordinator, which the functional-first direction does not authorize; if an owner insisted, it is a new design | A crash matrix showing either order can orphan a permit or a claim; then a proposed protocol with recovery proof. Recommendation: do **not** admit; accept the one-database atomic permit plus inspect-based recovery. |
| B3 | A symbolic "settlement verdict" beyond the existing NOT_ESTABLISHED boundary | Settlement is a distinct financial obligation; defining it from local usage/provider reports risks equating reconciliation with settlement; the original specification keeps them separate | A frozen table of provider-report/usage/overrun cases with an independently expected verdict that never calls local evidence settlement. Owner must decide whether this is needed for functional acceptance. |
| B4 | A real grant/authority lifecycle source (dynamic principals, revocation propagation, credential rotation) | The current Policy is a startup-loaded fixture; the test-only grant tables are stand-ins. A real lifecycle changes the authority model and needs its own threat/verification plan | One authenticated principal change reflected atomically in the same revision used by admission; revoked grant refuses launch while unrelated job remains eligible. Real credentials push part to C. |

### 2.C Blocked on external authority/funding

| ID | Gap | Blocking dependency | What would unblock |
|---|---|---|---|
| C1 | Actual provider route/model/account terms and entitlement | Real account observations, provider catalog, route permission; ASES-38/20 owner evidence | Current exact account/meter/route observation with owner/payer/unit/period and entitlement, from an authorized source |
| C2 | Real caller authentication and credential isolation | Production identity/credential authority; no authenticated principals on this VPS | A qualified gateway deployment with authenticated UIDs/credentials and bypass tests |
| C3 | Paid/subscription/postpaid funding, caps and exposure | Operator funding decision and actual billing terms; no paid route authorized | Explicit owner-approved funding source, currency/period/cap, and charge evidence contract |
| C4 | Off-host archive restore and durability | A second host/storage location and access authority | Verified remote backup download and restore to a new scratch DB on a second host |
| C5 | Independent ASES-7/13 review and acceptance | Owner-selected eligible model families, approved routes and funding; current panel not complete for this material | Frozen packet SHA, three distinct eligible families, raw terminal reports, adjudication |
| C6 | Production promotion or mandatory consumer dependency | Owner/operator release decision plus C1–C5 | An explicit promotion decision after functional acceptance; not implied by this packet |

### 2.D Classification counts and rationale

- **A:** 11 items (A1–A11). They reuse existing tables/transactions, have exact frozen red controls and positive neighbors, and do not settle a new semantic question. **Governing condition for A5/A6/A7:** they reuse *test-only* qualified contracts; promoting them into the controlled gateway is routine engineering only under explicit owner acceptance of that contract. They are not automatically authorized by A-class classification, and §5.1 repeats this condition. The packet does not treat them as production authority.
- **B:** 4 items (B1–B4). Each changes a semantic/authority model or would introduce a distributed transaction. None is needed for the first functional slice if the owner accepts full-view-all-owners, one-database permit atomicity, the existing settlement boundary and a fixture grant source.
- **C:** 6 items (C1–C6). No amount of local symbolic testing can discharge them; they require real accounts, credentials, funding, a second host, or owner-funded independent review.

**No gap is classified C merely because its real-world version is hard.** The symbolic functional slice (A-class) can proceed without C1–C6; it must not claim their conclusions.

---

## 3. Smallest functional integration slice (`RS-FI-1`)

### 3.1 Goal

Demonstrate one controlled, end-to-end Solver-assisted launch through the **existing** gateway and Falsework launch journal, with:

- exactly one one-use permit per `(job, launch_id)`;
- exact attempt/request/discovery identity bound at reservation and consumed at intent;
- three symbolic meters across three accounts, all-or-nothing;
- uncertain-effect recovery by inspection, never blind replay;
- revocation/price/entitlement refusal after ACK that retains the reservation;
- exit evidence, finalization, overrun/deficit and a reconcile result that never claims settlement.

### 3.2 Non-goals (explicit)

No new allocator, ledger, gateway, scheduler, provider adapter or mandatory dependency. No paid funding, real provider, model inference, credential, production deployment or optimization. No partial-disclosure model, no cross-database atomicity claim, no settlement claim. Falsework and PJS remain independently usable without the Solver.

### 3.3 Actors and trust boundaries

```text
Falsework LaunchJournal (SQLite, chats)
  └─ optional Solver Authority + Permit adapter (new protocol implementations, injected)
       └─ resource-gateway (Unix socket, SO_PEERCRED)  [existing]
            └─ controller request subprocess          [existing]
                 └─ resource-control Store (one SQLite DB) [existing]
                      ├─ jobs / claims / events / usage_events / provider_reports
                      └─ symbolic meters A/B/C (synthetic catalog)
Falsework Native adapter (symbolic launcher)
  └─ deterministic external effect keyed by attempt_id (mock; no provider)
```

Trust rules: caller identity comes only from the OS peer boundary; bindings/grants come only from trusted gateway configuration or existing catalog/account records, never request JSON; Falsework's request/discovery fingerprints are computed from the exact request and discovery; the Solver's permit is non-serializable and returned only by the Rust transaction.

### 3.4 Exact identities to bind

| Identity | Producer | Where bound |
|---|---|---|
| `attempt_id` | Falsework `LaunchRequest` (`launch.py:52-85`) | Rust proposal/intent; journal primary key |
| `request_fingerprint` | `LaunchRequest.fingerprint` (`launch.py:68-70`) | Rust proposal/intent; `Authorization.request_fingerprint` (`117-124`) |
| `discovery_fingerprint` | `Discovery.fingerprint` (`launch.py:102-104`) | Rust intent; `Authorization.discovery_fingerprint` |
| `launch_id` | Solver `begin_launch` argument (`lib.rs:776`) | `jobs.launch_id`, `LAUNCH_INTENT` payload (`806-807`) |
| `job_id` | Solver proposal | `jobs.id`, claims, events, usage |
| meter owner/payer/provider/product/period/unit | Existing `Meter`/`Account` + trusted binding | Claims and receipt envelope |
| `packet_sha256`, source 40-hex, route 5-tuple | Falsework request | Journal canonical request; never inferred |
| receipt envelope `(id, job, attempt, binding, amount, occurred, received, source)` | Collector | `usage_events` + `EXP_RECEIPT`-style event |

Rules: `job_id` and `attempt_id` are related explicitly (one job per attempt); do not silently conflate them. `launch_id` must be the Falsework attempt identity (or an explicitly recorded one-to-one mapping) so that a replay of the same attempt is a Solver observation, not a new dispatch. No caller-supplied qualification flag is accepted.

### 3.5 Transaction shape

**Rust side (the only atomic permit unit):**

1. `quote(proposal)`: validate environment account A, per-claim meter owner/account, caller/project grants for every claimed account, trusted route/funding bindings, free-only zero price, freshness and forecast; all balances must fit. Optional attempt identity must be complete and well-formed.
2. `reserve(proposal, expected_catalog, at)`: `BEGIN IMMEDIATE`; exact replay by canonical proposal; insert one job + all claims + `RESERVED` event; no partial allocation. The slice requires `attempt_id` to be unique across jobs (the current schema has no such column).
3. `acknowledge(job, ack_id, expected_catalog, at)`: revalidate current terms; bounded replay; never ACK from a stale revision.
4. `begin_launch(job, launch_id, identity, expected_catalog, at)`: `BEGIN IMMEDIATE`; only AUTHORIZED; exact identity equality with the reserved proposal; half-open expiry; launch-current revalidation; state → LAUNCHING and one `LAUNCH_INTENT` event containing `launch_id`, `attempt_id`, `request_fingerprint`, `discovery_fingerprint`, catalog revision, `dispatch_granted:true`; return `LaunchDispatch` once. Replays return Pending/Running observation and no grant.
5. `observe_launch` / `observe_launch_exit`: exact launch identity and process identity; record evidence; never dispatch.
6. `observe_usage` / `provider_report`: append-only; job-attributed receipt must match exact attempt/meter/owner/period and envelope; external/unassigned usage is recordable without a job attribution.
7. `finalize`: intent-backed RUNNING requires exit evidence; CLOSED releases by state; overrun remains visible.
8. `reconcile`: balances/deficits/stale; literal NOT_ESTABLISHED settlement.

**Falsework side (durable attempt first, permit second, no fake atomicity):**

1. `prepare_dispatch`: validate; fresh discovery; exact `Authorization` fingerprints; `BEGIN IMMEDIATE` journal claim insert (`claimed`) before any external mutation. This is the existing behavior (`launch.py:281-337`).
2. Optional `Permit.acquire(request, discovery)`: call Solver `begin_launch` with the exact identity. `DispatchGranted` → continue; `PendingObservation`/`RunningObservation` → do **not** call `native.start`; inspect/reconcile. Record the permit outcome in the journal before starting.
3. `native.start` only with a granted permit. On success `acknowledge_dispatch`; on any exception state `unknown`, never a second start (`launch.py:339-390`).
4. Recovery: `inspect` by exact attempt/native identity; Solver `resume_view`/`begin_launch` replay by exact attempt; never blind submit (`launch.py:392-449`, prior art `control.py:648-667`).

**Why this ordering:** the Rust `begin_launch` transaction is atomic within one SQLite database. The Falsework journal is a second database. Claim-first, permit-second guarantees no permit is consumed without a durable attempt record; a crash leaves a durable claim that can be inspected. The reverse order could consume a permit with no attempt record. The slice therefore preserves the real invariant (one dispatch intent per `(job,launch_id)`) and does **not** claim a distributed transaction.

### 3.6 Invariants and controls

| # | Invariant | Existing mechanism | Slice control | What it does not establish |
|---|---|---|---|---|
| I1 | Mixed-account identity and all-or-nothing | `reserve` IMMEDIATE + claims PK + balance; composed predicate | A/B/C reserve → (60,30,900); missing B grant → unchanged | Real account authority |
| I2 | Unknown is never zero or capacity | `balance` unknown branch; provider phases; Falsework unknown | No-watermark report → reported+local; unknown phase holds | Provider truth |
| I3 | One dispatch intent per (job, launch_id); replay observes | `begin_launch` state machine + `LAUNCH_INTENT` | Two contenders → one grant; replay → Pending | Adapter honesty if it ignores the in-process permit |
| I4 | Post-intent crash is unknown reconciled by inspect | LAUNCHING + intent + `resume_view`; Falsework inspect | Reopen → Pending; Started/NotCreated reconciled; finalize refused while LAUNCHING | Provider-side idempotency unless attempt key is used |
| I5 | Revocation/price/entitlement after ACK retains reservation, refuses launch | Catalog revision + `validate_launch_current` | Revoke/price change → refused; state AUTHORIZED; claims unchanged | Real grant lifecycle |
| I6 | Exit evidence holds; finalize releases; overrun is deficit | `observe_launch_exit`; `finalize`; `balance`; `job`; `reconcile` | Exit observed → still reserved; finalize → released; overrun → deficit | Financial settlement |
| I7 | Reconcile never claims settlement | `reconcile` literal | Exact output; mutant emitting settled fails | Actual settlement |
| I8 | Replay never repeats an external effect | Journal + one-use permit + attempt-keyed mock | Lost ack → unknown; second dispatch → no second start | A dishonest adapter |
| I9 | Receipts bind exact attempt/meter/account/period/envelope; unassigned actual debit preserved | `observe_usage` replay/conflict; scope receipt; external wrapper | B receipt accepted once; wrong attempt refused; external debit recorded | Provider authentication |
| I10 | No partial allocation under contention | SQLite IMMEDIATE | Two connections → one success, exact balances | Power-loss proof |

### 3.7 Reuse map (no new substrate)

| Need | Reuse |
|---|---|
| Reservation/allocation | `jobs`, `claims`, `events`, `balance()` |
| Permit/one-use intent | `begin_launch`, `LAUNCH_INTENT`, `LaunchDispatch`, `jobs.state` |
| Attempt/request/discovery identity | Optional typed fields on `Proposal` + intent payload; Falsework fingerprints |
| Mixed-account authority | Existing `accounts`/`meters` + `Policy` grants + trusted bindings; composed/scope contracts |
| Usage/receipt | `usage_events`, `provider_reports`, `EXP_RECEIPT`-style event |
| Scope | Existing `Policy`/`Grant`, full-view and meter-scoped collector contracts |
| Recovery | `resume_view`, `observe_launch`, Falsework `inspect`/`recovery_eligibility` |
| Archive | `archive.rs` local export/verify |
| Symbolic external effect | Falsework `Native` mock / Rust `launch_mock` idempotent profile |
| Test harness | Existing cargo test targets + Python unittest discovery |

No new table is required for the ledger. A trusted binding source for the controlled path is an owner choice: extend `Policy` with typed bindings (recommended, no new service) or keep `exp_*` tables in a qualification build only. Either way bindings are never accepted from request JSON.

---

## 4. Test seams, external CI, controls, envelope and stop

### 4.1 Existing external CI workflows (ASES, `ac42305`)

| Workflow | What it does | Seam it protects |
|---|---|---|
| `.github/workflows/resource-reservation-boundary-replay.yml` | Fetches pin `ba0d979`, extracts `resource-control`, adds `launch_boundary_compare.rs`, `cargo generate-lockfile`, runs `cargo test --locked --test control`; then baseline red comparison (four named failures, "5 passed; 4 failed"), applies `launch-boundary.patch`, reruns comparison + control green | A1; TTL/expiry/launch-current/mock parity; positive neighbor/replay |
| `.github/workflows/resource-composed-transaction.yml` | Pin + launch-boundary patch + `install_experiment.py`; lock/SQL digests; `cargo test --locked --lib --no-run`; two red mutants (caller, expiry); green `composed_experiment::tests`, `control`, `launch_boundary_compare` | A5, A7, A9; mixed-account atomic admission; launch revalidation |
| `.github/workflows/resource-composed-scope.yml` | Adds `install_scope.py`; red mutants `FULL_SCOPE`, `ATTEMPT`, `REPLAY`; green composed tests, `control`, `launch_boundary_compare`, `access` | A5, A6; all-owner view, attempt-bound receipt, replay |
| `.github/workflows/resource-specification-composition.yml` | Builds Haskell typed interpretations with `ghc -O2 -Wall -Werror`; runs `pilot.py`/`verify.py`; emits SQL, extended SQL and dependency projection | Source of the generated predicate used by the transaction extension |
| `.github/workflows/resource-reconciliation-integration.yml` | Pin + patch + bulk/integration installers; snapshot API replay | C09 diagnostic context; not required for the permit slice |

The five ASES workflows cited above declare `workflow_dispatch`; I did not audit the triggers of the other resource workflows. The cited workflows run on public `ubuntu-latest` and upload no artifacts/caches in the steps read. They fetch the exact pin into `$RUNNER_TEMP`; they do not compile on this VPS.

### 4.2 Existing external CI workflow (chats)

| Workflow | What it does | Seam |
|---|---|---|
| `.github/workflows/falsework-execution-tests.yml` | `workflow_dispatch` + push on `falsework/decision-trace-20261211`; ubuntu-latest; 10-minute timeout; `python3 -m unittest discover -s tools/falsework/execution -p 'test_*.py'` | A11 and all Falsework launch-journal regressions |

### 4.3 Red controls and positive neighbours

**Existing (must be retained):**

| Control | Expected red | Positive neighbour |
|---|---|---|
| `launch_boundary_compare` on pin | `ttl_exact_boundary`, `reservation_exact_expiry`, `account_expiry_mock_parity`, `shifted_forecast_mock_parity` fail | `future_observation_rejected`, `catalog_shrink_or_price_change_refused`, `late_debit_refused`, `positive_neighbor_and_replay`, `cross_account_claim_refused_atomically` pass |
| Composed transaction mutant: caller removed | `composed_missing_caller` fails | `composed_reservation_replay_and_reopen` passes |
| Composed transaction mutant: inclusive expiry | `composed_exact_expiry` fails | Valid neighbor at `T+9` passes |
| Scope mutant `FULL_SCOPE` | `scoped_full_view_requires_all_owners` fails | Full viewer sees original job/events |
| Scope mutant `ATTEMPT` | `scoped_receipt_roles_and_binding` fails | Valid B-only collector records B usage |
| Scope mutant `REPLAY` | `scoped_late_overrun_and_replay` fails | Exact envelope replay is idempotent |
| Rust `control` target | Existing red/green neighbors including overrun, unknown coverage, decreasing reports, cancellation | `multi_meter_failure_is_atomic_and_valid_neighbor_is_admitted`, `distinct_connections_compete_under_sqlite_transaction` |
| Falsework `test_launch.py` | Lost ack/unknown, wrong native identity, timeout, silent process | `test_no_second_active_attempt_for_same_session`, `test_observation_disconnection_reopen_stays_unknown_no_second_start` |

**New controls for RS-FI-1 (each must fail on the unmodified candidate and pass after the bounded change, behaviorally, not by compile error):**

1. Identity mismatch: begin with wrong request fingerprint → refused, no intent; exact identity → one grant.
2. Second dispatch: two contenders → exactly one DispatchGranted; replay → PendingObservation.
3. Mixed missing grant: B caller grant absent → atomic denial, no job/event.
4. Revocation/price/entitlement after ACK → refused, reservation retained.
5. Unknown coverage: no watermark → reported+local, never zero/extra capacity.
6. Crash after intent: reopen → Pending, no second grant; inspect reconciles.
7. Receipt wrong attempt/envelope → refused; exact replay once.
8. Finalize overrun → reserved released, usage retained, deficit visible.
9. Reconcile settlement mutant → exact NOT_ESTABLISHED assertion fails.
10. Falsework permit mutant → no second `native.start`; path without permit still launches.

### 4.4 Envelope

- **Source:** exact pins in §1.6; no floating dependency; lockfile generated in CI and hash recorded (existing practice).
- **Data:** synthetic A/B/C only, free-only zero price, no real account IDs, no private project data, no secrets.
- **Runtime:** one SQLite database per test, one host, deterministic mock external effect, no network, no provider, no model inference, no GPU.
- **CI:** public GitHub-hosted `ubuntu-latest` only; no paid runner, artifact or cache upload; existing cargo test targets and Python unittest discovery; bounded to the existing workflow timeouts (Falsework 10 minutes; ASES workflows have no explicit timeout in the files read, so the stop rule is the test-set bound below).
- **Test-set bound:** one frozen test module per side (Rust functional permit/invariants; Python permit adapter) plus the existing regression targets; no property-generator expansion, no performance measurement, no cross-language fuzz campaign.
- **Change bound:** `resource-control` `lib.rs`/`access.rs`/`main.rs`/gateway/local path and tests; Falsework `launch.py`/`test_launch.py`; one optional integration harness. No new crate, Python package, service, daemon or ledger. No production gateway deployment.
- **Authority bound:** caller/project grants and bindings are controlled fixtures or trusted gateway config, not authenticated production policy. Results are implementation/qualification evidence, not production authority.

### 4.5 Stop rule

Stop when all of the following hold, or a concrete blocker is recorded:

1. Every new red control fails on the unmodified candidate for the expected behavioral reason and passes after the bounded change.
2. Every positive neighbour and every existing regression target in §4.3 is green.
3. The five original §8 scenarios (45/30, 45/60, 60 env/30 agent, competing reservations, crash/replay at commit/ACK/external effect) each map to at least one integrated case, or the exact missing predicate is recorded.
4. I1–I10 each have a test or an explicit NOT-RUN reason.
5. No unresolved material obligation remains inside the A-class slice.

Then stop. Do **not** automatically expand to B1–B4, paid/live route, optimization, property campaigns, production promotion or a new reviewer panel. A B-class question returns to the owner; a C-class dependency is recorded as blocked. Enlarge only after a new owner decision.

---

## 5. Admission status and exact next owner decision

### 5.1 Status of this packet

- **PACKET_ONLY:** documentation and source classification; no runtime code, no experiment, no build/test, no review.
- **Runtime verification: NONE.** No build, test, install or provider call was executed for this packet. Every red/green expectation in §4.3 is a design control to be executed in external CI, not an observed result here; no A-class item is runtime-verified by this packet.
- **A-class (routine bounded engineering verification):** eligible under the functional-first operator decision and the supporting-systems runbook lane 2 as stated in the task context, **except as qualified next**. This packet does not itself dispatch work; an owner must accept the exact slice and CI envelope.
- **A5/A6/A7 are conditional, not automatically authorized.** They promote the test-only composed/scope contracts into the controlled gateway. They remain routine A-class only if the owner explicitly accepts that promotion; without that acceptance they stay blocked and any attempt to proceed requires an ASES-28 classification. Their appearance in the A table is a proposed classification, not lane-2 authorization.
- **B-class:** NOT admitted. B1–B4 require ASES-28 owner admission with necessity, exact plan, envelope, independent review and stop before any dispatch.
- **C-class:** blocked on external authority/funding; no local test can discharge them.
- **Independent review:** NOT PERFORMED. The task states a different-family auditor will check this work later; this packet is not that audit and does not self-waive it.

### 5.2 Exact next owner decision

One decision is requested from the ASES-39/WNASES-61 owner, coordinating ASES-20 (route/authority), ASES-38 (observation) and ASES-28 (admission):

> **Accept RS-FI-1 as A-class routine bounded engineering under lane 2** with (a) full-view-all-owners disclosure for composed jobs, (b) no cross-database atomicity claim (durable Falsework claim first, one-use Rust permit second, inspect-based recovery), (c) the existing settlement boundary (`NOT_ESTABLISHED_BY_LOCAL_LEDGER`) unchanged, (d) a controlled symbolic A/B/C free-only fixture, and (e) an explicit decision on A5/A6/A7: accept promoting the test-only composed/scope contracts into the controlled gateway, or reject and keep them blocked. Authorize exactly: Rust identity binding + gateway launch operations/scoping + optional Falsework permit adapter + the invariant controls in §4.3, with the envelope in §4.4 and stop rule in §4.5.
>
> **Or**, if any item is not accepted as routine (including A5/A6/A7 without an explicit promotion acceptance): classify it as a new ASES-28 experiment with necessity, exact plan, bounded envelope, owner disposition, applicable independent review and stop before dispatch, and keep the rest of the slice blocked.

No production promotion, mandatory Solver dependency, paid route or new gateway is requested. If the owner does not decide, the default is **not authorized**; this packet does not infer approval.

---

## Appendix A. Bounded defects recorded, not changed

| Defect | Source | Why not fixed here |
|---|---|---|
| ACK replay can return literal `AUTHORIZED_REPLAY` for a CLOSED job | `lib.rs:646-648` | Trivial bounded defect; task says record rather than change without admission. Smallest discriminator: a CLOSED job with matching ack returns the literal while its state is CLOSED; consumers must read job state, not the string. A fix would return a state-specific replay or restrict the branch to AUTHORIZED/RUNNING. |
| Inclusive TTL/expiry at the pin | `lib.rs:120-123,153-156,653,801,916,1064` | Already corrected by the qualified `launch-boundary.patch`; applying it is A1, not a new unqualified change. |
| Mock launch duplicates launch-current validation and omits account freshness | `lib.rs:905-937` | Already corrected by the same qualified patch (A1). |
| Launch operations absent from controller request surface and gateway allowlist | `main.rs:9-40`; `access.rs:40-45` | Functional gap A3, not a silent fix; requires owner-accepted slice. |
| Job-attributed cross-account usage refused | `lib.rs:945-951` | Intentional guard at the pin; A6 requires the exact-attempt receipt contract rather than deleting the guard. |
| `reserve` replay bypasses current validation after catalog change | `lib.rs:615-623` | Intentional idempotency: it returns the prior reservation and creates no new effect. Recorded as a semantic boundary, not a defect. |
| `expire_unlaunched` leaves claim rows after EXPIRED | `lib.rs:1062-1073`; balance excludes EXPIRED `507-510` | History retention by design; capacity is released by state. Not a defect. |

## Appendix B. Explicit non-claims

- No build, test, install or provider call was performed for this packet.
- No claim that the Rust pin is the current main tree, an installed copy, or production.
- No claim that the A-class slice is admitted; lane 2 is task-context authority, and owner acceptance is still required.
- No claim that test-only composed/scope contracts are production authorization.
- No claim that `reconcile` settles, that a provider report is a bill, or that finalize is financial settlement.
- No claim that three model names are three independent families; no review was performed.
- No claim that Falsework or PJS requires the Solver; the permit is optional and both remain independently usable.
- The S1 invariant summary and runbook lane 2 were supplied in the task context, not read from Projektor or a repository file in this session.
