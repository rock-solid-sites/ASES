---
title: Progress with optimistically staged effects
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Independent-progress-and-joint-acquisition.md
  - docs/research/kernel-0/substrate-reduction/Stable-decisions-without-revalidation.md
  - docs/research/kernel-0/substrate-reduction/Guarded-acceptance-and-its-observation-boundary.md
  - docs/research/kernel-0/When-recovery-can-promise-a-bound.md
last_updated: 2026-12-01
---

# Progress with optimistically staged effects

Staging work before one protected publication can remove long-held cross-scope reservations. It does not assure eventual acceptance if every staged result is tied to an exact predecessor that other work can keep invalidating. Fair service of attempts and fair access to a valid acceptance opportunity are distinct promises.

## Decision and model

The [joint acquisition result](Independent-progress-and-joint-acquisition.md) gives a limit for irrevocably held crossing supports. A different design keeps preparation immutable and authority-free until an exact protected operation selects the whole result. This study asks under what progress profile that substitution works. The [stable decision result](Stable-decisions-without-revalidation.md) addresses safety of reusing a prepared choice after interference. Here separate that safety claim from retry and eventual successful acceptance.

A complete captured request q is held by a surviving owner. Each attempt reads a protected predecessor, stages an exact successor and result using that predecessor, and tries one protected publish. In the first candidate the guard requires the preparation's exact predecessor version to still be current. A version change never reuses a still-confusable code. A failed attempt has no authoritative effect and can be safely discarded. The descriptor and actual request binding survive repeated preparation. Other authorized operations may change the predecessor between any two steps. Primitive actions themselves can complete in finite time. The caller's future cooperation is unnecessary.

If q's specified outcome becomes denial due to a real intervening authority change, an exact denial is a required resolution. The starvation comparison uses an always-valid q whose normative successful effect stays possible. Every failing publish is caused solely by stale preparation.

## Finite interference yields a tight retry bound

Suppose at most B changes that invalidate q's captured predecessor are permitted before q resolves. Service its attempts in succession, each reading a new predecessor after any prior failure. A failed compare at publication proves at least one invalidating change between its own read and publish. Because these intervals do not overlap, different failures consume different changes from the budget. Thus there can be at most B such failures and the next attempt can publish if its remaining qualified prerequisites are met. The bound is on retries, not elapsed time, execution instructions or physical timing. To attain B failures, deliver exactly one invalidating change between the read and publish of each of the first B attempts, then leave the next predecessor intact.

If preparation and acceptance are separate and invalidation is unbounded, interpose one such authorized change in every attempt. All prepare and compare steps can receive finite service and every intervening writer can complete. Q never succeeds. A scheduler fair to attempts is compatible with this trace. Strong fairness of the exact successful admission action, when that action is recurrently enabled and can be taken at those instants, is a stronger scheduling and availability premise. The ordinary guarantee that a thread eventually gets another turn does not supply that premise.

An unrelated field update can suffice to break a global predecessor compare even when it leaves q's rightful effect and reply unchanged. Shrinking the compared predecessor to a sound sufficient projection can prevent that source of invalidation. Doing so is safe only if the actual installation preserves unrelated updates and q's effect, reply and current authority are determined at the real cut. A stale whole-image write with a local compare does not meet that condition.

## When staging actually removes the long reservation

Consider a stricter candidate for preparation. Everything that may wait on a caller or external input is captured as immutable, bound, non-authoritative evidence first. The remaining logical decision and relative effect are a finite local operation on that evidence and the authoritative current state. Admission uses a protected queue of complete ready descriptors. It selects and computes under one surviving owner's protected step, or under a reserved finite service segment. No independent long operation holds another scope across that segment. Incomplete descriptors hold no shared effect authority.

In the bounded owner profile, this can accept crossing-support requests in a serial order without reserving those supports during the arbitrary staging delay. When a ready request gets its turn, the owner computes its exact decision from the current state and binds the result there. The holder's finite local segment completes while protected access holds. With fair service and finitely many earlier ready requests, each ready obligation can resolve. Independent originally incompatible descriptors can keep staging without themselves constituting blockers. This is a construction with protected internal progress assumptions, not a deduction that external application changes are atomic.

If a valid effect depends on further asynchronously qualified work on the **selected** predecessor, that work may not fit the local segment. Possible premises include a protected opportunity with a terminal-progress promise, authorized nonconflicting precomputation, the finite invalidation bound above, or an exact reference that permits deferral while readiness is lost. Keeping a durable intent may allow completing a differently specified external obligation. Relabelling a different computed target as the original accepted result is not a substitute.

**Cheapest falsifier.** For a claimed live optimistic owner, make q's effect remain valid and deliver one permitted version change after every prepared read and before its publish. If q's attempt continues to receive service while every acceptance fails, the promised progress lacks an opportunity premise. For the local-segment alternative, hold one incomplete descriptor indefinitely and require a distinct ready descriptor to reach its exact outcome under the current guard.

**Assurance.** The retry bound, separating schedule and short protected segment refinement are hand deductions. They distinguish request readiness, authority at effect, and eventual service. No implementation was chosen and no experiment or proof execution ran.
