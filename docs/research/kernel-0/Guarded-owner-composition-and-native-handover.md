---
title: Guarded owner composition and native handover
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
last_updated: 2026-12-11
---

# Guarded owner composition and native handover

The owner-local profile supplies selective Work Unit replacement under a fixed, protected route contract. Its native effect is the SQLite commit of the selected route, a local value change or shared claim, and any bound outcome. This is a reference realization for the stated limits. The full execution engine and adoption remain separate programme gates.

## Scope and source

The reference is the [guarded continuing-owner candidate](./Proof-target-for-a-guarded-continuing-owner.md#completion-candidate-for-kernel-0-and-work-units--2026-12-11) at PR144 checkpoint `87c9b785063488e1b8fb7cff108e1f64d782bd0f` and Console receipt `e130dfc7-1cd7-4600-97b1-4ab23033ce91`. The operator's December 11 prospective envelope authorized bounded local proof, exploration, implementation and verification on the existing checkpoint lane. The [composition registration](./guarded-owner/registration.md) and [route registration](./guarded-owner/kernel0-route-verification-registration.md) record their scopes.

One owner is trusted to serve a provisioned Work Unit. Two stable positions share the selected state. At P, independently provisioned X, Y and Z have distinct worker channels with only one selected at a cut. At Q, its original route remains selected. Management has an independently issued channel. The owner orders replacement, first use, shared capacity allocation and owner continuation at one durable commit boundary. Recovery trusts the qualified persisted database and its host storage contract. This envelope assumes an isolated, trusted supervisor and native owner, immutable route provision, a single writer and no rollback of qualified storage. It covers loss of the owner process and replies both before and after commit. It leaves hostile machine administration, arbitrary storage rollback, dynamic route reuse, cross-owner completion, deadlines and fairness open. The bounded claim is one-use and has separately authorized settlement. Settlement preserves the original binding and does not reuse that capacity.

## Formal and bounded results

| Evidence | Result | Limit |
| --- | --- | --- |
| [Route comparison](./guarded-owner/kernel0-route-refinement.smt2) | Z3 4.13.3.0 matched all eleven authorized outcomes. Fixed origin and structurally closed routing agree at an effect cut under their respective premises. Cached capture and stale recovered authority have countermodels. | One decision cut. Event delivery and owner storage are premises. |
| [Composition](./guarded-owner/composition.smt2) | Z3 4.13.3.0 proved eight obligations by excluding countermodels, with four satisfiable controls covering restamping, early acknowledgement, global invalidation and a legitimate current effect. The view and reply formulas agree for arbitrary integer-position and key indexes under faithful origin binding. | One-step simulation and inductiveness under the staged publication contract. The SQLite and process assumptions enter through the realization check. |
| [Bounded exploration](./guarded-owner/explore.py) | 23,954 distinct states, 884,930 candidate edges, maximum depth seven. Rejected five mutants for old-authority admission, retained-result overwrite, global reset, stale recovery and always denying. | Two positions, two keys per position, three P tenures, one pending message, one shared capacity and qualified/unavailable cuts. |
| [Native trace refinement](./guarded-owner/check_trace.py) | Four real process histories with 41 checked replies and 13 durable worker effects. Each observed snapshot, fresh effect, exact replay and negative response agrees with the reference. All five modified traces were rejected. | The observed instrumented schedules and the fixed process/custody envelope. |

The finite-trace argument starts with the provisioned view and empty receipt namespace. Selected successors have a corresponding guarded reference step by composition query 01. An interrupted private draft stutters by query 06. Queries 02–05 and 07–08 preserve bounded capacity, unrelated positions, retained bindings and the public no-mutation and recovery observations. Applying these obligations inductively gives finite traces with those projections for this abstract publication contract. A lost commit response is unknown in the caller's view. Its actual selected result is determined by the durable cut and can be observed through the bound result. Permanent route custody supplies the origin premise. An erased-origin design requires closure of old delivery paths before the same observation may be reused.

## Native source correspondence

| Boundary | Realization and observed control |
| --- | --- |
| Provenance | The trusted supervisor grants each fixed worker a single inherited unnamed Unix sequence-packet socket. The owner derives the position from that endpoint. Payload attempts that carry authority fields, malformed packets and worker management operations receive no effect. The fixture checks each worker has only its endpoint and standard streams. A worker-only libseccomp allowlist prevented direct database read/write opens in the captured host. |
| Actual ordering | The owner uses one private writer lock and SQLite transaction. It compares the selected route inside the same protected transaction as the value or capacity change and the stored receipt. Management selection changes only the position whose expected current route matches. No new policy is inferred from worker-supplied fields. |
| W5 | X commits while selected. Actual X and Y processes subsequently issue fresh offers as retired routes and are denied at the owner, while Z and the original Q can still commit. Exact historical X replay and separately authorized settlement remain available after replacement. Settlement also succeeds after the X process exits. |
| W6 | In one ordering X actually commits before selection. In the other a complete X offer is queued on its original kernel channel, Y is durably selected first, and X is rejected after owner restart with no bound result. A same-key delayed X offer also conflicts with the selected Y effect after two handovers. Capture preserves the original socket endpoint throughout both histories. |
| Recovery | SIGKILL before commit leaves no accepted binding. SIGKILL after commit but before reply preserves the exact effect across restart. A committed replacement with lost reply restores Y, denies the buffered X request and makes repeated expected-X selection conflict. A missing database refuses startup. |
| Base W1–W4 | Launch and process custody remain separate from this owner-local prototype. Older reference captures and exact source corresponding limits are in the earlier adequacy crosswalk. The 78 reported PR42 cases covered W1 and W4 targets. The W2/W3 cold suite capture at `aab258485b282c3b665e53623fe808dba048ea08` has different kernel gateway/Store bytes from PR42, so replay or source-specific correspondence at the intended final pin is still required. |

Worker Landlock preflight returned `Function not implemented` and the namespace probe could not map a UID. The trial therefore used the available libseccomp filter and actual capability-only sockets for fixed worker processes under a trusted supervisor. It makes no stronger claim about arbitrary same-UID actors outside the controlled fixture. A first three-case suite passed before the lost-management-reply case was added. The reported four-case capture includes the revised instrumentation and uses the exact source pins below.

## Reproduction and acceptance boundary

The [artifact and receipt manifest](./guarded-owner/evidence/manifest.sha256) pins the retained source and evidence. Route, composition, exploration and native outputs are retained under [evidence](./guarded-owner/evidence/). The Z3 library verifier source is `tools/researcher-harness/qualification/z3_replay.py` at ASES `a40e4c142f88db0ef6196e9870f52d77633df2c8`. Its file SHA-256 is `cde54b55759ad6ebddef628776e3c03784f9191be048c5e9ec31405a258f1c18`. The verifier uses native library `/lib/x86_64-linux-gnu/libz3.so.4` with SHA-256 `7accc397d4ac387468b09489bdaff9d82bfac4ca6a7e339b8fbb2167edf9c1c0`. Observed native runtime is CPython 3.12.14, SQLite 3.53.1 and Linux libseccomp with SHA-256 `c851a2378b4ef3a42ada5f8ff1604ad38f6bbcafa2aeea3f6680160d628c2f27`.

From the `guarded-owner` directory, on a matching isolated environment:

~~~sh
sha256sum -c evidence/manifest.sha256
timeout --signal=KILL 30s python3 -I -B explore.py
timeout --signal=KILL 60s python3 -I -B verify_native.py > /tmp/guarded-owner-trace.jsonl
timeout --signal=KILL 30s python3 -I -B check_trace.py /tmp/guarded-owner-trace.jsonl
~~~

Run the pinned Z3 driver once for each SMT input under the registered wall bound and compare the eleven and twelve ordered results with the retained solver outputs. Process IDs, transient paths and wall times in a fresh native capture are expected to differ. Compare semantic results by running the independent trace checker on the fresh capture.

The named G3 obligations and G4 owner-local W5/W6 seam have local verification evidence. The retirement of arbitrary dynamically rebound routes and an integrated claim that subsumes the W1–W4 custody route remain unverified. G5 independent replay, cross-family review and owner acceptance are separate. The next exact integration check is focused W2/W3 cold replay on PR42, followed by closing the integrated exposure and custody matrix at the chosen pins.

## Integrated follow-up

The [subsequent acceptance record](./Guarded-owner-integrated-acceptance.md) records successful W2/W3 cold replay at PR42, the real launch-to-owner handover bridge and the independent solver cross-check. It supersedes the follow-up replay gap above for the exact fixed launcher arrangement.
