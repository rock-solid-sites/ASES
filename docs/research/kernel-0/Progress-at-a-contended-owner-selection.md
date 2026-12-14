---
title: Progress at a contended owner selection
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/Recoverable-owner-selection.md
  - docs/research/kernel-0/When-recovery-must-make-progress.md
last_updated: 2026-12-01
---

# Progress at a contended owner selection

A protected selector serializes a choice in one affected scope. A stronger service promise can make that single scope capable of wait-free consensus. The Evidence Packet's continuing Work Unit requirements do not specify that progress profile. Which failure and reply contract the selected scope offers determines whether that lower bound applies. [Evidence Packet](Kernel-0-Evidence-Packet.md) · [Recoverable owner selection](Recoverable-owner-selection.md)

## One bounded selection object

Fix a persistent scope, expected predecessor and a single initially open choice of successor. Any of n callers may present an eligible proposal. Assume eligibility and proposal custody for these inputs survive independent caller stoppage and cannot be revoked during the choice. Every actual selected value was submitted by an eligible caller. At most one distinct successor becomes selected, and the result remains current throughout this one-shot use. Each caller continuing to take steps can get an exact selected result in finitely many of its own steps, even when any subset of the other callers stops permanently. This can be one guarded selection call returning the result, or an equivalent combination of selection and settlement observation. In either case, permission to return a final unresolved reply would weaken the premise.

A caller with consensus input b submits an eligible immutable descriptor encoding b. It decides the input encoded by its returned selected result. Every decision equals a proposed input by qualified selection, all decisions agree by unique stable selection, and every continuing caller decides by the service promise. This implements deterministic wait-free n-process consensus. Distinct descriptors can carry the same input without affecting the reduction. For a two-process binary test, the scope needs only two semantically distinct eligible input values. This is a single affected scope, even if everything outside it is independent.

In the standard asynchronous shared-memory model with only atomic read/write registers, deterministic wait-free two-process consensus is impossible under crash-stop. The reduction therefore rules out a read/write-only client implementation that also promises this strong profile, with no additional surviving service or synchronization premise. A trusted linearizable write-once selection with exact readback is sufficient *as an assumed boundary*. It does not establish how a realization implements that boundary, or that a CAS instruction on caller-controlled bytes enforces scoped eligibility and custody. [Herlihy, *Wait-Free Synchronization*](https://doi.org/10.1145/114005.102808)

## A two-caller profile can expose less

For exactly two eligible callers, even a wait-free `won` or `lost` return can suffice when `lost` proves that the other caller was irrevocably selected and `won` certifies one's own selection. Before attempting the choice, each caller publishes its input in its own readable register. A winner decides its own input. A loser can deduce which other caller won, and the winner's input is already readable regardless of its later stoppage. In this profile an ordinary rejection due to staleness, validation or deferral cannot be treated as `lost`. For three or more eligible callers a loss alone does not identify which other caller won. The arbitrary-n reduction needs a qualified result path or other evidence identifying the same chosen value. Role restrictions can also make the reduction inapplicable if different proposals never have simultaneous eligibility in one scope.

## Where the lower bound does not transfer

- A named owner that remains available, receives requests and grants one proposal can serialize the decision. Its availability is an explicit progress premise. The independent stopping of all client contenders does not describe every necessary actor in that realization.
- A service can promise guarded safety while allowing round cancellation, contention deferral, unreachable recovery, or an announced readiness wait. Such a service needs positive controls for the progress it actually promises. The consensus reduction needs every continuing contender to reach a stable decision under the stated failures.
- An accepted obligation can select its exact descriptor while an external effect remains pending. The selection profile may already suffice for the reduction. A proof of its agreement and progress establishes no bound on eventual external application.
- Independent scopes need no global common winner by this argument. Coupling their choices is a separate effect and observation requirement. A uniquely pre-authorized proposer may avoid contention altogether.

**Disposition.** Compare owner candidates under declared progress assumptions and the exact meaning of a terminal loss or settlement response. The minimal guard needs to preserve scoped uniqueness where the contract demands it. Wait-free choice among independently stopping contenders also needs synchronization power beyond read/write registers alone. This conclusion does not require a global ordering service or a normative Kernel-0 selector API.

**Basis and cheapest falsifier.** This is a hand reduction to the stated shared-memory impossibility, not a new result about underlying schedulers or primitives. To challenge the strong profile, let two management callers propose different eligible immutable descriptors, stop one after each possible protected step, and ask whether the other can get a final authentic choice without further action by the stopped caller. Include a solo legal case and distinguish the old accepted descriptor from an unresolved staged proposal. A permanent dependency on a stated surviving owner makes the progress profile different. No concurrency trial, implementation or proof runner was invoked.
