---
title: Logical completion for the reusable pair holder
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
  - docs/research/kernel-0/substrate-reduction/Destination-acknowledged-pair-holder.md
  - docs/research/kernel-0/substrate-reduction/NAND-pair-holder-phase-refinement.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
  - docs/research/kernel-0/substrate-reduction/Selective-reset-evidence.md
last_updated: 2026-11-30
---

# Logical completion for the reusable pair holder

A protected holder can implement the bounded pair law with one terminal completion per changed destination. The terminal completion must bind the current install, certify the value at the relevant effect boundary, and establish that old work cannot affect subsequent uses. Separate positive and return receipts are useful when publication has to occur before an endpoint can retire. Neither receipt polarity nor NAND-specific sensing is required by the pair law itself.

## Decision and trust boundary

The live decision is whether the reusable pair holder needs a distinct write-phase handshake and sender-controlled withdrawal in its logical interface. The answer affects what a realization must supply and which minimality claims the pair slice supports. Use the fixed protected lanes and `pair` catalog of the [existing bounded holder](Destination-acknowledged-pair-holder.md#candidate-and-comparison-contract). The reference permits temporary unavailability, retains exact outcomes for complete accepted offers, and requires coherent successful reads. It permits loss of delivery to an original executor while the protected holder survives. It gives no holder-crash recovery, fault tolerance or deadline claim.

As required by the [Evidence Packet](../Kernel-0-Evidence-Packet.md#verification-requirements), take the described primitive behaviors below as explicit trusted premises. Prove the sequencing and publication above them. The original pin-level reports on draft PR #144 at `6bb5530cc2245d6f523e5bffd9ed1bf382dee9b1` remain conditional historical cases. They help identify late effects and stale acceptance as logical failure modes. They impose no physical realization or qualification obligation on this construction.

## Contract at the consequential boundary

Consider a finite set of protected destinations for the selected representation. A destination can be a current storage location or an independently delivered effect that the visible commit claims to have performed. Pure diagnostic or passive display paths do not belong to that commit claim. A public use that depends on a later copy must establish readiness before accepting that use.

| Trusted logical service | Required behavior in this profile |
| --- | --- |
| Protected capture and access | Accept a complete authentic offer once, store the descriptor independently of the caller, and give one surviving holder custody. Before in-place installation, prevent a new conflicting use and drain, isolate or pin any already admitted use. No bypass can observe a partial image under the current authority. An incomplete offer holds no shared reservation. |
| Destination install | For a destination that needs adjustment, accept the current bound target once or with idempotent effect under the same custody. Before reporting terminal completion, establish the intended value at the destination that matters, with no older or current outstanding action that can later change the qualified value or remain usable as a future authority. A protected fence can make still-present traffic ineffective. Under the no-write case and the restored quiescent invariant, an unchanged destination keeps its existing value. |
| Completion reception | The holder can recognize the terminal result of this invocation at its consequential receiver, with no old completion that can pass as current. A direct call return, an isolated receive object, or a reusable endpoint receipt with separately proved freshness can implement this service. A final state sample or successful send alone does not establish the terminal property. |
| Protected result acceptance | Supply a local acceptance event for an immutable payload in the currently owned slot. Only the holder can cause the event. The receiver either stays in that reservation domain or can make its older uses permanently ineffective at future acceptance. This service need not judge whether the accepted payload is a legal resolution. |

Progress is a separate premise. For each admitted valid request in the positive sequential profiles, the surviving service can complete its finite internal operations, and any completion path used in the witness execution is delivered in finite time. No postcapture step depends on the originating executor. Correctness of a completion report and the existence of a completion schedule are distinct contracts.

## Composition with one terminal completion

Let the protected predecessor be `s` and the reference successor for a committing capture `a` be `t`. For an independently stored pair, freeze `D(a)={i | s_i ≠ t_i}` before issuing any install. Keep the holder and read exclusion until publication and reuse conditions hold. On commit, issue one bound install for each `i∈D(a)`, in either order or independently, and record that invocation's terminal completion at the holder. For each unchanged destination, no new install is needed. If an interface mandates an independent effect even on a same-value operation, put that effect in the required set and obtain fresh completion. On denial, issue no installs.

Once the needed terminal completions have been consumed, the holder enables its single publish transition. That transition submits the computed exact result under the local descriptor and changes the slot from unpublished to published at the successful local acceptance event. A published slot has no publish transition. If a chosen result interface separates send from acceptance, the acceptance must still be bound to this invocation and any retry must preserve that single event. Only then reopen after closing or transferring the old result lifetime. A same-value committed offer with no changed destination still takes a new protected capture and result acceptance. A denial with the same payload takes its own no-write result. The finite holder state is one occupied descriptor, a set of pending destinations, and one local result acceptance state. The trace can use unbounded occurrence names as proof variables without the controller storing them.

**Safety proof.** At free boundaries the actual protected value equals the last published value and no old consequence can interfere with reuse. Capture establishes exclusive custody and the exact reference predecessor. During installation every temporary raw image is hidden from successful conflicting uses. At result acceptance, each changed destination has its terminal result for this capture, and each unchanged value follows from the free-boundary invariant and absence of a new write to it. The outcome is exactly the reference outcome, and one local acceptance emits it at most once. Closure restores the same free-boundary invariant at the new value. A protected read at the free boundary sees that value and can keep a sealed copy after capture. Induction on boundaries, or stuttering refinement over finite prefixes, gives the projected serial trace. Each incomplete operation contributes no early result to that trace.

The positive witness delivers all terminal completions, takes the enabled local result acceptance, and closes the slot independently of the initiating executor. With no destinations to change, publication has a path from the current descriptor alone. An incomplete offer in one lane cannot occupy the holder. A complete offer from the other lane still has a witness schedule. A valid isolated request whose trusted service can stall forever does not get a stronger progress guarantee from this proof.

An elementary example is one surviving owner of two protected registers. It writes each changed register in private while current reads are excluded, and uses the return of the ordered elementary write as its terminal event. That example assumes bound ownership, terminal single-register writes and protected observation. It needs no externally visible drive release, reusable level receipt, whole-pair atomic register, or particular storage circuit. The result acceptance still has a one-shot protected cut. This is a logical witness using an explicit primitive profile, with no claim about conformance of an unexamined platform.

## When an omission is distinguishable

| Weakening | Short separating history |
| --- | --- |
| Accept completion without current effect evidence | In `00→11`, deliver X and the controller's apparent readiness, but retain old Y at an independently delayable consequential destination. If the same local evidence permits publication, it claims `11` while the pair is still `10`. Hold only the unobserved Y path, then deliver it and require a positive. |
| Reuse a channel after value agreement while old work can still act | Complete a first install of Y=1. Let a duplicate old install or an old authority survive. Install Y=0 under the next capture. Deliver the surviving Y=1 action afterwards. Correct current data at either earlier publication has supplied no fence against the late effect. Either exclude this trace by the trusted service or prove the old action cannot affect any later authoritative use. |
| Reuse receipt equality without current binding | Complete A and leave an old completion matching the next expected value. Capture B and withhold B's independently delayable install. If B's guard can use A's completion, it can publish early. A matching current value is safe to reuse only when the no-write invariant supplies it, independently of the old receipt, and there is no required new outbound effect. |
| Treat endpoint activity as result identity | Two complete authorized copies of `pair(3)` from `11` can both leave the destinations quiet. A complete denial can also issue no endpoint writes. The result history distinguishes them through protected capture and acceptance. A data-only event alphabet misses that distinction. |
| Await a terminal result while withholding the event that enables it | If retirement depends on result acceptance and that acceptance waits for terminal retirement, the first valid write has no positive schedule. The same applies to requiring a live read that is only enabled after publication. This is a causal cycle in the protocol, despite every primitive being correct. |

These histories establish why the stated distinctions matter in this profile. They do not establish a universal minimum number of wires, state variables or primitive types. The lower bound is the need to distinguish the relevant histories at each consequence where the reference outcomes differ.

## Disposition

Keep the four-phase design as a conditional witness for an endpoint whose withdrawal is permitted only after publication. Retain its invariant `L_i ≤ P ≤ H_i ≤ C ≤ L_i+1` for that protocol. In the terminal profile, change the protocol order and use its own finite invariant. For each endpoint, the number of issued installs minus the number of accepted terminal results is zero or one. An occupied commit publishes only with all its pending installs cleared, using the corresponding current completions. The old four-phase counts do not supply an additional semantic obligation.

The [changed binary cell construction](https://github.com/rock-solid-sites/ASES/blob/96214ba075c96c02e3e9158b49e069bb941ad884/docs/research/kernel-0/substrate-reduction/Transition-acknowledged-changed-cells.md) is a link encoding for the terminal profile when the qualified data value changes at each endpoint participation. The [immutable selection construction](Publication-without-pausing-readers.md) removes the separate pair destination from the contract if the value returned is a protected immutable name and there is no separately mandated effect. If the chosen substrate cannot offer terminal installation, exclusion, or an equivalent fence at an independently mandated effect, that is the remaining logical interface issue. The suspended physical branch supplies no prerequisite for the logical theorem.

**Assurance.** The transition mapping, induction and falsifiers are source-based hand deductions. Confidence is high for the defined serialized profile. Availability of the required interface, platform correspondence, arbitrary failure recovery and independent proof replay remain separate claims.
