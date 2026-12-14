---
title: Acquiring settlement evidence without losing the choice
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Settling-with-interdependent-owner-evidence.md
  - docs/research/kernel-0/Recovery-as-repeated-decisions.md
  - docs/research/kernel-0/Moving-unsettled-delivery-between-effect-owners.md
  - docs/research/kernel-0/What-receipt-release-is-allowed-to-forget.md
last_updated: 2026-12-01
---

# Acquiring settlement evidence without losing the choice

A lawful effect-side operation can supply a distinguishing reply on success and destroy the only path to exact settlement when that reply is lost. Bounded progress needs a choice that remains possible after every observation permitted by the actual operation, including uncertain outcomes. The continued availability of evidence can be part of the protected effect contract.

## A finite recovery decision

Fix one obligation and a finite set of authoritative states $S$. A state includes the actual effect dispositions, available evidence, and the relevant guards and custody. A nonempty set $B$ of states represents all states consistent with the collector's current observations. In each state $s$, let $L_s$ contain the exact terminal settlements lawful through the protected decision at that state. A settlement is available at $B$ if one plan belongs to every $L_s$ for $s \in B$. Include the required service and the use-cut validity of that plan in the decision contract.

The collector can also choose an acquisition action $a$. It may offer $a$ only when that offer is authorized and safe in every state in $B$. A protected offer can be safe even when some states require a guarded refusal with its declared footprint. For each compatible state the model supplies the possible successor states and collected observations. For an observation $o$, keep the nonempty set

$$
\operatorname{Post}(B,a,o)=\{s' : s \in B \text{ can take }a\text{ to }s'\text{ and produce }o\}.
$$

The bounded comparison uses actions with at least one modeled outcome in each compatible state, and a service premise covering that outcome. A timeout can have successors with different actual dispositions. It counts as a completed observation if the interface exposes a bounded wait and a qualified unknown outcome. A service that can wait forever needs a separate progress premise. Allowable interference between collections and the final use needs to be represented or excluded by protection. [Repeated recovery decisions and belief updates](Recovery-as-repeated-decisions.md)

## Exact test for a bounded number of acquisitions

Let $R_0$ contain all beliefs where a common settlement is already available. To construct $R_{k+1}$ keep $R_k$ and add every belief with a uniformly admissible acquisition whose every possible observation has a nonempty successor belief in $R_k$. Quantify over the observations with at least one possible successor.

Membership in $R_k$ is equivalent to the existence of a safe policy guaranteed to reach a settlement in at most $k$ acquisitions in this model. At rank zero use the common protected decision. Otherwise select the action witnessing membership and follow its observed successor. Each action decreases the remaining rank. In the other direction, the first acquisition of a policy with the bound must be safe across the initial belief. Each possible observation leaves a policy for at most one fewer acquisition. Induction gives membership. The construction uses a least region for reaching a settlement. The earlier greatest-region result concerns the different obligation of remaining able to answer every future admitted request.

The finite iteration stabilizes. For a belief outside it, every uniformly safe action has a possible observation that also remains outside it. This gives a falsifying observation tree for any proposed finite bound. The exact nonempty successor sets ensure each finite branch can come from a coherent underlying history. A ranked certificate requires neither a full recovered history nor the same plan on all branches. It requires a common lawful next action at each actual observation.

## A lost distinguishing answer

Exactly one of two parts applied and both delivery routes are closed. A collector knows the count of one, but its required named selection differs between the two histories. The only precise historical witness is accessible through a protected consume operation. The operation returns the applied name while retiring the witness. With an allowed lost reply, both histories can produce the same timeout after retirement. The action was authorized, and the count remains one. The timeout successors still need different plans and now offer no further acquisition. The initial belief has no bounded exact-settlement policy through that interface.

Change the retirement contract so the consumed witness leaves a durable, independently readable observation bound to the original obligation. A normal response distinguishes immediately. A lost response leaves an authorized read of the same observation in both possible histories. The revised interface admits settlement within two acquisitions if both services satisfy their bounds. One implementation can retain the observation at the retiring owner. A transfer can instead demonstrate durable custody at the receiving owner before allowing the old detail to disappear. The required ordering covers the cut where the collector disappears after retirement and before receipt. [Release permissions and historical limits](What-receipt-release-is-allowed-to-forget.md)

There is a separate failure when each hidden state has a locally safe route, but every available first offer is forbidden in some compatible state. A protected conditional proposal with a state-bound harmless refusal can change that model. Its actual effect remains subject to the effect owner's guard. The refusal must supply precisely the observation assumed by the successor proof, and an uncertain reply may still leave several states feasible.

## Scope and verification

The decision depends on what settlement must expose. A profile permitting only the certified count can already answer in the lost-witness example. A profile promising the exact selected part needs enough surviving evidence for that choice. The result identifies an effect-and-custody obligation when a candidate operation removes evidence. A separate global audit log is unnecessary when a smaller retained observation suffices.

The argument is a hand deduction for a finite exact belief model with declared action outcomes. The shortest discriminating history retires the sole witness and loses the reply, with a positive control retaining a readable bound observation at that same cut. Proof obligations for a realization include complete timeout successors, actual rejection footprint, and liveness of the surviving read. The next question is how much of the original witness must survive when the later collector will also have observations from other owners.
