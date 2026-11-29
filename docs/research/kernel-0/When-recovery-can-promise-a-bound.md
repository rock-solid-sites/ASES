---
title: When can a Work Unit promise bounded recovery?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-recovery-must-make-progress.md
  - docs/research/kernel-0/Composing-owner-progress-under-shared-scheduling.md
  - docs/research/kernel-0/Finding-a-common-lease-window.md
last_updated: 2026-11-29
---

# When can a Work Unit promise bounded recovery?

A Work Unit can prove that every fair execution eventually settles an obligation and still have no uniform upper bound on the wait. This matters if an implementation uses a finite retry allowance or advertises a recovery deadline. A proof of eventual progress alone supplies neither bound. [Recovery under fairness](When-recovery-must-make-progress.md)

## Eventual success and its limits

Consider a graph with a pending state having a self-loop and a continuously enabled discharge action. Weak fairness rules out staying on the loop forever. For every finite bound n, however, a run can take the loop more than n times and then discharge. That run is fair and violates the proposed bound. The example uses one fixed finite graph and every delayed prefix has a legal continuation. An admission policy that stops after a fixed number of attempts could therefore discard valid work despite a correct eventual-success proof.

Quantify the new assumption at the actual owner action. “Receives a turn within b opportunities” is a different property from “receives the discharge action within b steps,” since the turn might serve unrelated work. If the owner is intermittently eligible, a progress proof may count eligible opportunities across disabled intervals. Clearing that counter on each disable or process restart can defeat an aggregate bound. If the contract counts physical time, there must also be a bound on how long an opportunity, action or restart can take. [Shared-owner scheduling](Composing-owner-progress-under-shared-scheduling.md) · [Effect-time clock evidence](Finding-a-common-lease-window.md)

## Exact finite-state test and a cheaper positive certificate

Fix an exact finite graph of admissible finite prefixes for one still-pending obligation. Include actual failure, authority and scheduling rules. Add any bounded scheduling counters as graph state, and keep genuine witnessable observations of discharge. Each path in this graph must be a possible prefix of a declared execution. A permanently blocked state needs a stutter if time or the chosen step count can still advance there.

A uniform step bound exists exactly when the reachable pending portion has no cycle. If a cycle is reachable, traversing it any number of times leaves arbitrarily long admissible pending prefixes, even if fairness forbids staying in it forever. If the graph is acyclic, the longest pending path determines the latest possible pending observation. Longest-path dynamic programming on the acyclic graph gives an exact bound in this model. With nonnegative fixed edge durations, a uniform bound on elapsed time in pending prefixes exists exactly when no reachable pending cycle has positive total duration. Contract the zero-duration strongly connected components and take a longest weighted path. If edge weights are only upper bounds, this gives a sound deadline bound provided the tightened graph is acyclic after contracting zero cycles. A positive cycle of upper bounds is a counterexample only if the actual durations can be realized repeatedly in one admissible run. To turn a finite pending-time bound into a wall-clock completion promise, include waiting, a bound for the discharge edge and the relevant time-divergence assumption. An infinite zero-time path is no proof that a discharge occurred.

A simpler sufficient certificate uses an integer rank r≥0 while an obligation remains pending. If in each block of at most b steps the obligation either discharges or its rank falls by at least one, then discharge occurs within b(r₀+1) steps from a start of rank r₀. Keeping the same pending incarnation in the monitor is essential, since a fresh operation must not reset or overwrite that promise. The [Lean proof](proofs/BoundedRecoveryProgress.lean) checks the incompatibility of eventual completion with a uniform bound in the delay family, and the integer-rank bound in block units.

**Disposition.** The native Work Unit seam still needs a declared environment and protected discharge observation. A proposed cap on attempts, process time or wait cannot be inferred from eventual behavior. Check a finite trace model for arbitrarily repeatable pending prefixes or supply a justified rank and per-block bound. No native timeout or scheduler trial was run.
