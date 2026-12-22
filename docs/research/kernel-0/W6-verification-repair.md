---
title: W6 verification repair and guarded-owner discriminators
version: 0.1.0
program: ASES
layer: Research
document_type: Verification record
status: Experimental
authority: Derived
last_updated: 2026-12-22
---

# W6 verification repair

The delayed-reply counterexample is now reproduced against the unchanged guarded owner, and the verification layer is repaired within its fixed-route local fixture. The original [findings](W6-decision-and-reply-order.md), implementation, verifier, manifests and evidence are retained. No new primitive or owner change was needed. This advances experimental evidence, not programme acceptance.

## Result

The native owner and workers from main at `2263921c0af02759ca8489c4f1c06f794b406330` match the original frozen input SHA-256 values. An unprivileged local Linux run used the actual Python owner, inherited Unix sockets, SQLite commit boundary and seccomp workers. The fixture polls a protected history observation without consuming X's reply; time only bounds the test, never supplies the ordering witness.

| Case | Protected evidence | X outcome | Y/Z outcome |
| --- | --- | --- | --- |
| `accepted_unread` | Exact X receipt before issuing selection; same receipt after selection, before X reads | accepted(1); subsequent fresh X denied | Y accepted(2); independent Q accepted(1) |
| `parked_fresh` | X excluded from dispatch, select succeeds, receipt absent before restart releases X | denied, still absent | Y accepted(1); Q accepted(1) |
| `direct_jump` | One selection 0->2, full unchanged claim/snapshot frame | X and skipped Y denied | Z accepted(1); Q accepted(1) |
| `settlement_frame` | Snapshots before/after selection with active and settled claim | no implicit settlement or reversal | successor accepted |
| `wire_boundary` | Boolean position/expected/key, extra fields, exactly 512 and 513 byte packets | malformed requests rejected; 512 accepted; 513 rejected with absent key | valid retry accepted(2) |

The old checker rejects the actual accepted-unread history at its first positive protected read (predicts absent); with history reads projected out, it rejects the delayed accepted reply (predicts denied). The revised checker retains each possible decision/result separately from delivery, explores admissible pending-worker permutations between observations, checks exact responses and carries forward distinct states. Its fixture-specific gate additionally demands the actual-order witnesses, not just a consistent explanation. Held ingress and the specific crash-cut grammar remain explicit restrictions. Unrecognized schedules, arbitrary crashing with outstanding unheld calls, empty packets and resource-exhausted replay are outside the modeled profile. A legal trace by itself does not prove correspondence.

## Other discriminators

- The corrected portable composition SMT input keeps queries 01--10 and 12; replaces query 11 with 11a (correct Q projection vs reference, UNSAT) and 11b (actual all-route overwrite mutant, SAT) under identical lawful-selection premises. The separate selection-frame input explicitly includes the claim binding and settlement bit: correct frame UNSAT, auto-settlement SAT, dropped settlement SAT, direct jump SAT. This is a selection-only lemma, not a claim that settlement was added to the whole original composition model.
- Bounded exploration includes all valid target jumps and checks equality of the entire expected successor on selection. It explores 25,774 states and 1,077,106 transitions through depth seven, rejects eight mutants, and does not claim unbounded verification.
- The new reference matches the native wire decoding rather than equating JSON booleans and integers. Case coverage checks include fault identities, startup refusal reason, specific W6 witnesses, and final states. Fifteen altered-trace controls are rejected; the old checker red controls are separate. The replay is not a general authentication or complete scenario-certification system.

## W1--W6 crosswalk

Use the exact table in [review-question-v2.md](guarded-owner/review-question-v2.md). W1--W4 below are retained evidence from the exact [PR42 source](https://github.com/rock-solid-sites/ASES/tree/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control), not freshly executed Rust tests in this repair. The original custody capture records four zero exits in [exits.txt](guarded-owner/evidence/custody/exits.txt) and the raw logs in the same directory.

| Clause | Source and precise retained evidence |
| --- | --- |
| W1 | **Composite evidence:** [control.rs:278](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/control.rs#L278) `launch_intent_is_one_use_durable_and_observations_are_idempotent` -> `w1_intent.log.gz` (uses synthetic process identity); [control.rs:366](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/control.rs#L366) `independent_begin_launch_contenders_receive_one_dispatch_capability` -> `w1_contenders.log.gz` (races four contenders using the same launch ID `same-launch`, not distinct launch IDs). Actual native process launch is supplied separately by the retained integrated bridge; a single-history native launch followed by a distinct-ID `begin_launch` is not yet unified into one test. |
| W2 | [native_local_cold.rs:265](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/native_local_cold.rs#L265) `actual_gateway_loss_preserves_unknown_and_capacity` -> `native_local_cold.log.gz` and `cold/cold-history.json` (unknown, blocked finalize, held balances). The field `worker_exit_marker_after_release` is a pre-release sample: [source lines 371--380](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/native_local_cold.rs#L371-L380). Do not infer post-release cleanup from that name. |
| W3 | [native_local_cold.rs:178](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/native_local_cold.rs#L178) `cold_finalize_after_hot_exit` -> same log and nested `durable_exit_cold_finalize_history` (matching start/exit, held before finalize and released after), plus missing-exit refusal in W2/control tests. **Not evidenced in retained PR42 cold suite:** refusal of an exit record with a mismatched process identity or a finalize call with a mismatched launch ID while capacity stays held. |
| W4 | [native_unlaunched_cancel.rs:319](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/native_unlaunched_cancel.rs#L319), [383](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/native_unlaunched_cancel.rs#L383), [444](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/native_unlaunched_cancel.rs#L444), [471](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/native_unlaunched_cancel.rs#L471), [621](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/native_unlaunched_cancel.rs#L621) -> `native_unlaunched_cancel.log.gz`, `cancel/` including lost-reply replay, already-launched refusals and two-gateway orders. |
| W5 | Fresh old four-case suite `handover` and `delayed_fresh`, plus `accepted_unread`/`direct_jump` controls. Same owner position, exact retained history, fresh old-route denial and successor progress. |
| W6 | `accepted_unread` and `parked_fresh` in new native evidence, checked both for consistent history and the separate pre-selection/held witnesses. No inference from timestamps. |

## Reproduction and acceptance boundary

Revised code is beside the frozen source in `guarded-owner/`. Run from that directory in an isolated unprivileged Linux workspace with Python 3.13, SQLite, libseccomp and Z3 library. In the captured run: Python 3.13.5, SQLite 3.46.1, Z3 4.13.3.0. Input hashes match the original pinned files and the exact revised scripts. The original native suite was replayed once to establish compatibility with the revised checker; the new suite was rerun after correcting two harness/checker defects (owner-start fault field misclassification; accidentally mutable expected snapshot aliasing recorded data). The final trace is from corrected code, not a repaired trace. Preserve the originally retained evidence separately.

```sh
sha256sum -c repair-inputs.sha256
timeout 60 python verify_native.py > /tmp/original-native.jsonl
timeout 60 python verify_native_v2.py > /tmp/native-v2.jsonl
timeout 30 python check_trace_v2.py /tmp/original-native.jsonl /tmp/native-v2.jsonl
timeout 30 python controls_v2.py /tmp/original-native.jsonl /tmp/native-v2.jsonl
timeout 30 python explore_v2.py
timeout 30 python run_smt_v2.py
```

[Evidence directory](guarded-owner/evidence/w6-repair/): raw native traces, exact exit results, replay results, controls, exploration, solver results and hashes. All six commands exited zero. The original frozen proof inputs and traces remain unchanged. Revised SMT input was checked by Z3 only; cvc5 rerun on revised inputs, independent replay of the actual fixture, independent model-family review, and operator adoption remain pending. W1--W4 are not requalified beyond existing source-pinned evidence. This is not a proof of unique minimality or a production implementation. The immediate repair is to ORDER verification: protected admission and commitment are not the same event as observing the response.

## Independent review & cross-solver remediation (2026-12-22)

A four-family independent clean-room panel (**Claude Opus 5.5**, **Gemini**, **Inkling 2 Small**, and **Qwen 4**) plus independent local replay and `cvc5 1.3.3` execution confirmed no owner defects and confirmed the W6 decision-order separation, while identifying six narrow verification-layer fixes now applied on this branch:

1. **Cross-solver SMT-LIB 2.6 portability:** Replaced the Z3-only symbolic `as const` array shortcut in `composition-standard-v2.smt2` query 11b with a portable two-store overwrite, removed the unnecessary narrowing premise from query 11a, fixed query 10 to define an explicit `publish-at-prepare` mutant, and added `(set-info :status ...)` tags. Both **Z3** and **cvc5 1.3.3** now agree on all 13 composition queries and all 6 strengthened `selection-frame-v2.smt2` queries (which now also reject no-op and wrong-intermediate-route mutants).
2. **Tightened case gates & exact types:** `check_trace_v2.py` now enforces exact `int` types on route/fault fields (closing Python's `True == 1` loophole), uses exact JSON comparison (`same()`) across gate checks, requires post-supersession fresh-X denial in `accepted_unread`, requires before/after unchanged frame snapshots in `direct_jump`, and requires an observed final snapshot matching the model state on all v2 cases and `handover`.
3. **Independent unread-datagram witness:** `verify_native_v2.py` performs a non-consuming `MSG_PEEK | MSG_DONTWAIT` socket peek in `parked_fresh` after selection and after the absence read, witnessed by `check_trace_v2.py`.
4. **Structured outcomes:** `check_trace_v2.py` classifies cases as `witnessed_order` vs `consistent_history` and emits structured JSON with exit code `2` on `UnsupportedTrace`.
5. **Expanded mutant suite:** `controls_v2.py` now rejects **20** altered-trace mutants (all 15 original plus 5 new gate/type/peek controls).
6. **Honest W1/W3 attribution:** Updated the crosswalk above to mark W1 as composite evidence and explicitly note the unevidenced W3 mismatched-identity leg.
