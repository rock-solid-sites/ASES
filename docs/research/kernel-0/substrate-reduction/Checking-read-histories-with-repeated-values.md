---
title: Checking read histories with repeated values
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Checking-coherent-cuts-across-independent-positions.md
  - docs/research/kernel-0/substrate-reduction/Minimum-observer-pause-for-a-split-publication.md
  - docs/research/kernel-0/substrate-reduction/Retained-evidence-for-order-queries.md
last_updated: 2026-12-01
---

# Checking read histories with repeated values

A read of a recurring value can be compatible with several disconnected publication cuts. With one fixed writer order, choosing the earliest compatible cut for each read gives an exact test, even when the read precedence is only partially ordered. This recovers a legal explanation, with no claim that it reconstructs the actual cut read or the authority valid at a later effect.

## Decision and model

The [single-change observer result](Minimum-observer-pause-for-a-split-publication.md) distinguishes successful reads with some common linearization from reads tied to an exact publication event. The [earlier interval test](../Checking-coherent-cuts-across-independent-positions.md) supports per-owner interval constraints under several independent writer orders. The new question is whether a recorder can omit exact read-cut tags when a fixed writer's accepted history is already known, but the same read value can recur at nonconsecutive cuts.

Fix a finite accepted writer sequence with cuts `0,…,N`. Each published cut supplies the joint authoritative state needed for all defined read projections. Reads in this comparison do not change that state. Represent the real-time and other required read precedences by a directed acyclic graph. Include every precedence relevant to the same allowed history. For each read r, let `S_r` include exactly the writer cuts satisfying its observed value, trusted real-time constraints against writers, and any additional declared observation requirements. It can be an arbitrary subset, including the empty set. An exact publication observer can impose a strict cut restriction. Multiple overlapping writer orders, joint constraints across several read answers beyond their declared per-read sets and precedence, and concurrent mutating effects are outside the model.

An accepted explanation assigns a cut `c(r)∈S_r` and respects `c(r)≤c(s)` on every read edge r→s. Reads at the same cut can take different positions in the event history while observing the same state.

## Earliest-cut rule

Process reads in any topological order of the read graph. For read r, take the least member of `S_r` at least as large as every cut already chosen for its direct predecessors. Roots choose their least allowed value. Reject if no such cut exists.

**Necessity.** Suppose a feasible assignment d exists. By induction, for every already processed predecessor p the chosen `c(p)≤d(p)`. Hence the maximum used as the lower bound for r is at most `d(r)`. That feasible value is in `S_r`, so the rule succeeds and chooses `c(r)≤d(r)`. A failure proves no feasible assignment.

**Sufficiency.** The chosen values obey all per-read constraints and precedence. Group the reads by assigned cut. Execute the fixed writer sequence and insert each group at its cut in a topological order of that group's read edges. Every cross-group read edge points forward. The per-read writer restrictions already place each observation at a legal cut of the fixed writer sequence. This yields one legal history for all successful reads. The rule computes the pointwise earliest feasible assignment, independent of which read topological order is used.

For a failed read with a nonempty `S_r`, follow the predecessor that gives its greatest lower bound. Repeat at each earlier read in that chain. The sequence of those reads alone, with their original cut sets, reproduces the forcing bound and refusal: each selected predecessor was the maximizing one. An empty set is already a one-read contradiction. This gives a short, checkable counterexample in terms of the particular constraints rather than a full guessed global history.

## Holes matter

Let the writer publish scalar values 0, then 1, then 0, at cuts 0, 1 and 2. A read of zero has the compatible set `{0,2}`. Replace that set by its bounding interval and a zero read constrained to occur after observing a current one and before the cut 2 publication will falsely pass at cut 1. The exact rule rejects because the allowed zero cuts disappear under the required ordering. At the same time, two unpinned zero reads can remain legally explainable without a record of which zero occurrence they sampled when no other observation disambiguates them.

This is a condition for the promised **value trace**. A later authority use cannot assume it sampled the reconstructed cut. If the read returns an attributed position, supplies exact historical replay, or authorizes a later effect, those reference distinctions must be included in `S_r) or enforced at the actual consequence. The [order evidence bound](Retained-evidence-for-order-queries.md) counts information for a stronger exact-answer interface.

**Cheapest falsifier.** Find one zero-like recurring value and force a read of that value into the intervening gap with observed predecessor order or a publication seal. The positive control permits a reread after the value actually recurs, and checks a coherent explanation under the same known writer sequence.

**Assurance.** The greedy proof and failure certificate are hand deductions for fixed writer order and exact per-read cut sets. They do not compute an admissible writer order, identify missing provenance, or qualify a runtime observation path. No proof execution or new experiment ran.
