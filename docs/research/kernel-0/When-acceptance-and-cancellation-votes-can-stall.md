---
title: Can safe terminal votes still leave an attempt unsettled?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Which-quorums-can-recover-owner-selection.md
  - docs/research/kernel-0/Recovering-cancellation-without-retaining-every-attempt.md
  - docs/research/kernel-0/When-recovery-can-promise-a-bound.md
last_updated: 2026-11-29
---

# Can safe terminal votes still leave an attempt unsettled?

An owner can prevent conflicting certificates for acceptance and cancellation and still be unable to settle the attempt. Independent voters may commit to opposite decisions before either quorum forms. Individual quorum availability after a failure says nothing about whether this already split attempt can finish. [Quorum recovery and agreement](Which-quorums-can-recover-owner-selection.md) · [Terminal attempt semantics](Recovering-cancellation-without-retaining-every-attempt.md)

## Safety and neutral availability

Fix n≥1 authenticated voters, one attempt incarnation and two terminal outcomes. In this deliberately narrow model all voters are honest or unavailable. Each voter persistently casts at most one irrevocable vote for that attempt. An acceptance certificate requires a>0 votes, and a cancellation certificate requires c>0. Either side can collect any qualifying set. A vote on its own creates no physical effect. For the cancellation decision to exclude the real effect, every effective path must require a valid acceptance certificate, bound to the same attempt.

The thresholds exclude both certificates exactly when a+c>n, assuming both thresholds are within the roster and all independent voting choices are possible. If the sum exceeds n, their sets must share a voter, whose one-vote rule excludes the conflict. If the sum is at most n, distinct sets can each reach threshold. An already issued certificate may have escaped to a later effect gate. An unavailable validator or a forgotten local vote is therefore not permission to start over.

If all currently available voters start neutral, each outcome by itself can collect a certificate despite f omissions iff a,c≤n−f. This is an isolated proposal test, not a termination guarantee under competing proposals.

## Exact blocking split

Suppose m voters remain available and finish voting, while no unavailable voter has supplied a usable vote. With y acceptance votes and z cancellation votes, a stable unresolved state exists iff y+z=m with y<a and z<c. Such a partition exists exactly when

```
m <= a + c - 2.
```

For necessity add the two integer upper bounds. For sufficiency take y=min(m,a−1) and z=m−y. With irrevocable votes no later scheduling of these voters can decide the attempt. This is true even when every available voter was continuously responsive and all their votes were observed.

Consequently any safe threshold pair can encounter a stable split after a single allowed omission, if both votes can be cast independently before learning the other outcome. With n=3 and a=c=2, one omission still permits either isolated proposal, yet a one-to-one split freezes both. If everyone remains available and a+c=n+1, every complete partition produces a certificate. If a+c≥n+2, even all available voters can split below both thresholds. These are exact claims about the static one-vote model. They do not imply impossibility for a protocol that controls which conflicting votes can become irrevocable, uses another safely ordered round, or has a protected decision owner.

## Consequence for native retirement

An acceptance certificate and a cancellation certificate must describe the same physical acceptance boundary before threshold arguments carry the chosen safety guarantee. A live quorum query after old votes have escaped needs evidence about how those votes can still count. Permitting a voter to switch freely after a timeout could leave opposite valid terminal proofs in transport. A guarded round change would need its own proof that earlier votes or decisions are carried forward or cannot still be used. The actual pinned native path has a different owner/journal construction. Its eventless recovery contract remains undecided.

**Disposition.** Include a positive isolated cancellation history and a competing split when qualifying a distributed terminal-decision design. An experiment comparing actual protocols needs separate admission. The [Lean proof](proofs/IrrevocableDecisionVotes.lean) checks the blocking partition, the one-omission consequence and the complementary threshold control on Lean 4.19.0. The certificate semantics, availability model and physical effect correspondence are independent of that arithmetic.
