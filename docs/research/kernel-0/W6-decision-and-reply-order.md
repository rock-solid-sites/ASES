---
title: Guarded owner verification gaps and the W6 reply-order counterexample
version: 0.1.0
program: ASES
layer: Research
document_type: Verification note
status: Experimental
authority: Derived
last_updated: 2026-12-14
---

# Guarded owner verification gaps and the W6 reply-order counterexample

**Disposition.** Keep ISOLATE, CONNECT and ORDER as the working hypothesis. The immediate question is whether the evidence distinguishes correct and incorrect histories. The fixed-route source and retained traces support specific cases. They do not establish final acceptance. No in-profile authority violation in the owner is demonstrated below.

Use the [actual W1–W6 clauses](https://github.com/rock-solid-sites/ASES/blob/38a61d2c28c68bb6bc43c3d0d42d2b76a575a50f/docs/research/astra-prelaunch-20261123/WORK-UNIT-ADEQUACY-TEST-PACKET.md#L68-L73) alongside the [neutral requirements](Kernel-0-Evidence-Packet.md). The [review question](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/review-question.md) and [frozen input list](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/review-inputs.sha256) do not supply that table. Preserve the original evidence. A corrected packet needs the exact table, the frozen source identities, the original and revised checks, and the mapping from each claim to the histories that distinguish it.

## W6. Separate a delayed request from a delayed reply

Consider one fresh X increment A on an unused P key k with initial value zero, and one valid management replacement R from X to Y. No other mutation, failure or key reuse. Define c(A) as the protected decision on A, including refusal, and c(R) as the successful selection. The worker reads a reply at r(A). The [owner](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/owner.py) applies the request before sending its result. The [driver](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/verify_native.py#L109-L128) sends and receives in separate commands on a channel distinct from management.

The following is a source-derived legal schedule for an available X endpoint with space for the response. It is a proposed control, not a recorded run.

1. X sends A. The owner commits it and places accepted(1) on the worker channel. X does not yet read it.
2. The owner selects Y and the manager receives selected.
3. X reads accepted(1). A history query returns the original X binding. Y can increment under another key, obtaining 2.

Here c(A) < c(R) < r(A). No stale mutation occurred. The [trace checker](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/check_trace.py#L91-L105) queues the request at send, applies management at its trace row, then first applies A in the reference model at receive. It predicts denied on the unused key because Y is now current. Thus this checker would reject a legal W6 history if extended to that schedule. This is a limit of its current replay discipline.

**Two orders are necessary.** Suppose instead A is parked before admission, R commits, then A reaches the guard. This also has send(A) before the management reply before r(A), yet the correct result is denied, the key stays absent and a fresh Y increment returns 1. The timing of those three observations alone does not determine c(A). A branch that always accepts an old request sent before R would make the opposite mistake.

**A sharper discriminator.** With exactly these two operations and no other writers, query the owner for k after R and before reading X's reply. For a stronger witnessed order, also require evidence that the query itself is before releasing the parked offer in the second case.

| Protected order | Post-selection history for k | Delayed X reply | Y on another fresh key |
|---|---|---|---|
| X committed first | Exact X increment, result 1 | accepted(1) | accepted(2) |
| Selection first, X still parked | absent | denied | accepted(1) |

For the first row an authenticated history read **before** issuing R can force the intended preparation without consuming the worker reply. A post-selection history alone does not prove that acceptance preceded selection. A faulty late acceptance before that query could produce the same retained binding. Use an owner-bound decision witness or an earlier protected observation to distinguish those implementations. See [fixed handover order](When-handover-order-must-be-fixed.md).

## What the existing traces actually cover

At [the inspected revision](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/evidence/native.jsonl), the outstanding worker at selection in handover, delayed_fresh and lost_selection is route 0 under hold=0. The [driver](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/verify_native.py) and owner exclude that endpoint from dispatch until the subsequent restart. The held request did not already have an accepted reply waiting. No selection overlaps a worker in crash_at_commit. Therefore the counterexample does not overturn those rows.

- In handover, Y occupies P key 2 before X's delayed request resolves. X gets conflict. A mutant that remembers prior keys correctly but ignores stale authority on unused keys could pass that observation.
- In delayed_fresh, X is denied on a still-free key, history is absent, and Y subsequently succeeds on that key. This is the stronger stale-use discriminator. Keep it.
- In lost_selection, replacement commits without its normal reply. Retained selection and refusal of the old fresh offer are separately relevant.
- The [integrated bridge](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/evidence/integrated/trace.json) records actual custody and selected state. Its offer results alone do not encode an order witness for arbitrary outstanding calls.

## Formal target for the checker

Let H be the call and reply trace. Let E be independently justified owner facts such as held ingress, a protected snapshot or an attributed commit fault. Let L(H,E) contain serial decision orders respecting completed-before-invoked precedence, E, actual route provenance and the permitted recovery cuts. Each order must reproduce the exact replies, bindings, settlement and observed states under the reference law.

For ordinary history consistency require L(H,E) nonempty. For a claim about what **actually** committed before R, require evidence that rules out the contrary order independently of assuming the guard under test. Existence of a legal explanation cannot prove implementation correspondence. An unsupported schedule should be classified outside the checker domain, not as a failed owner. A single receive-order replay is justified only after its order is shown equivalent to the admissible decisions for that trace class.

## Additional errors and proof obligations

| Finding | Source-derived discriminator | Remaining obligation |
|---|---|---|
| SMT query 11 | [Standard input](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/composition-standard.smt2#L169-L174) and [original](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/composition.smt2#L169-L174) test replacement ≠ selected[Q]. Correct P 0→1, Q 3 already gives 1 ≠ 3. | Retain query 03. Construct a mutant writing replacement to every route and compare its Q projection against the reference. Under the same lawful selection and distinct routes, require the original frame violation UNSAT and mutant violation SAT. Two solvers agreeing on the old predicate do not fix its meaning. |
| Selection frame | [Exploration](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/explore.py#L89-L117) allows an active claim to become settled on selection. The claim tuple can remain equal. | On successful selection require the full successor to equal the predecessor with only the selected route changed. Reject auto-settlement and also a dropped settlement. The SMT View has no settlement field, so its equality cannot prove this obligation. |
| Skipped route | [Explorer](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/explore.py#L63-L68) increments the selected route by one. [Owner](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/owner.py#L139-L148) permits direct 0→2. The handover trace tries expected 0→2 only after 1 has already been selected. | Include a successful direct jump or prove a simulation hiding the intermediate state. Two observable selections admit a Y action between them. A single jump must not grant Y a turn. This is a coverage distinction, not a claim of a native defect. |
| Input domain | From initialization, select with position false, expected 0 and next 1 fails the owner's exact integer test. [Reference.manage](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/check_trace.py#L44-L65) treats false as equal to 0 and selects. Raw JSON text of a valid small worker offer is decoded by the owner, while Reference.apply expects an already parsed dictionary. | Specify wire bytes versus parsed records. Cover exact types, extra fields, valid padding at 512 bytes and truncation at 513. Exclude unsupported inputs explicitly if the checker remains fixture-specific. |
| Scenario evidence | [Trace checker](https://github.com/rock-solid-sites/ASES/blob/2c95ae83828afa1cc1623a061e31868c8852ad13/docs/research/kernel-0/guarded-owner/check_trace.py#L73-L135) checks an encountered fault but has no final consumed-fault obligation. Startup refusal checks the label without its reason. | Bind each case to required events, causes and identities. Reject omitted faults and missing startup evidence independently of pass markers. |
| W1–W4 custody | [Pinned cold test](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/tests/native_local_cold.rs#L371-L380) samples worker_exit_marker_after_release before persisting, releasing and waiting. | Preserve that pre-release sample. Do not infer failed cleanup or post-release observation from it. Map W1 dispatch and contention aliases to exact tests and raw command evidence. Keep unknown liveness, matched exit and unlaunched cancellation separate. |

**Priority.** Correct the review inputs and discriminators before extrapolating from the solver or trace counts. The smallest additional W6 case is an accepted X effect with its unread reply spanning replacement, paired with the existing parked-offer control. Keep the original fixed-route assumptions. Dynamic reassignment, physical deadlines and externally settled effects require separate contracts.

**Evidence status.** Source and retained-record inspection on main at 2c95ae8. The counterexamples are hand deductions. No new solver, worker, independent replay or model review was executed. The frozen implementation and its original evidence are unchanged.

**Follow-up:** [W6 verification repair and guarded-owner discriminators](W6-verification-repair.md) reproduces both protected orders against the unchanged owner and supplies the revised checker, proof inputs, controls and local evidence. The original findings and frozen inputs remain historical evidence. Independent replay, panel review and adoption remain open.
