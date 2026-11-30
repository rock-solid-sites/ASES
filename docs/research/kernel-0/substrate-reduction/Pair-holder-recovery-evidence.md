---
title: Recovery evidence beyond a surviving pair holder
version: 0.2.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/NAND-pair-holder-control-contract.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
  - docs/research/kernel-0/substrate-reduction/Pair-publication-by-immutable-selection.md
last_updated: 2026-11-30
---

# Recovery evidence beyond a surviving pair holder

Retaining the two state bits across holder loss would still leave two separate ambiguities. A legal pair may be a partial installation, and an unchanged pair cannot tell whether a submitted stutter already had an attributed result accepted. These examples make the scope of the surviving-holder premise precise. They do not add holder loss to the [admission target](NAND-Y-discriminator-plan.md).

## Exact indistinguishable cuts

Assume the holder's phase/capture state disappears, but some raw data cells survive. Freeze later access while recovering. Compare two traces:

| Recovery view | History A | History B |
| --- | --- | --- |
| Raw `01` | A legitimate `00→01` commit published and retired. | A legitimate `00→11` was captured but only Y had changed. Access was closed and no whole result was accepted. |
| Raw `11` with the same external retained request identity `q=pair(3)` | The authorized stutter `q` is pending and no protected outcome accepted it yet. | The stutter `q` published one committed outcome to an observer, and the holder lost the fact before recovery. |

In the first row, reconstruction from raw pair alone would reopen the same image in both histories. To retain the exact history, A owes the published `01`. B owes closure and permitted recovery of an in-flight action, with earlier published view `00`, and cannot claim `01`. Observing that `01` is a legal state does not establish a legitimate prior publication. In the second row, raw equality and request identity agree. If exact recovery is required, emitting `q` afresh duplicates B and discarding `q` omits A. An effect-side sink that can recognize a retry by exact identity and content may safely settle both, but that sink is the additional distinguishing evidence. Data idempotence alone leaves the second history ambiguous.

The pair-holder's runtime uses terminal receipt causality to protect reuse. A restarted controller can lose the fact that an old join high had actually been seen. It then cannot infer terminal retirement by a first low after recovery. A delayed old command, grant or high still held in another device can appear after that observation. Reopening requires preserving the old phase proof or establishing a new closure that prevents the old paths from being consequential. A reset at the controller need not travel to the actual gate. The timed comparator's two-low startup case is a concrete reason to keep the output gate fail-closed through qualification. [Timed startup deduction](Timed-direct-control-Y-candidate.md)

## Which stronger promise costs retained evidence

The base case permits a lost original reply and keeps the *holder* alive after executor loss. This scope requires neither nonvolatile storage of every response nor an unbounded audit history. For an independently requested stronger scope, suppose the system answers exact prior settlement for each of `N` distinct identities after a holder reset. Let each authenticated offer be a stutter on `11`, and choose independently whether it is submitted and published or left an offer. This is allowed by the bounded event envelope. The final image is `11` in all histories. The (2^N) subsets have different required answers to at least one identity query. Distinct answers require distinct retained states over all trusted evidence sources used in recovery. At least N bits of discrimination information are necessary for this family, in addition to any context needed to name and trust the identities. This lower bound does not apply to an interface that allows unavailable answers, limits outstanding settlement promises, or delegates durable evidence to a separate available trusted source. Such a source still counts in the combined retained state.

A single in-flight slot can avoid retaining a permanent sequence if it promises only exact continuation of that slot and establishes terminal retirement before reusing identity. A possible recovery protocol retains its authenticated descriptor, exact target and predecessor identity before any physical write. It holds a surviving effect gate closed, completes or repairs the controlled in-place installation, verifies actual published destinations, and settles using a durable outcome witness or a replay-safe typed sink. Recovery of a partially written data cell can be idempotent for the exact `pair` assignment. A second command remains unsafe if an old set/clear path is still physically live. This protocol introduces genuinely stronger trusted assumptions. Saving the descriptor does not make late traffic or the result sink trustworthy. A reference with a durable atomic immutable selector can preserve the old view during preparation, but needs that selector's durable write/selection contract and still needs attributed effects.

### Snapshot capacity under stalled delivery

In the independent pair slice, suppose N named reads can each finish protected capture, overlap later commits, indefinitely withhold delivery, and then query their exact captured pair. The writes can arrange any of the four pair values before each read. All sequences can end with the same current `00`. The (4^N) possible captured tuples are pairwise distinguishable by future read completion. At least (2N) bits of trusted retained value information are required across the parts of the interface that can answer the queries, even if the reader execution is the only component delayed. This holds even when a static table supplies all four literal values. A constant table supplies the decoding; each outstanding identity still needs its own binding unless the reader already possesses it. Any information exported to a surviving snapshot consumer counts in that interface.

Consequently a single protected snapshot slot can remove a reader's **delivery** delay from write exclusion without promising unbounded new captures during that delivery. The port can defer a new read, return a name whose binding has been transferred, or apply an explicitly allowed cancellation with causal retirement of the old output route. The writer's owned local result and a disappeared executor's remote reply must keep separate lifetimes. Choosing a bounded local slot does not require a time limit or a model that declares every long delay a cancellation. [Protected port contract](Protected-pair-port-retirement.md)

## Minimal adjacent discriminator

For future source reasoning, select the promise before the mechanism. If exact holder recovery matters, use the two cuts from the unchanged-value row first. Ask what trusted observation differs after reset. A later positive retry must return the actual old settlement or finish the pending slot once. A countersign based on Q, a single old receipt level or a log message not bound to the event fails the distinction. Separately compare valid completed `01` with incomplete `00→11` carrying only Y. If neither distinction is available, a fail-closed unavailable outcome preserves safety, while successful exact continuation remains unproved. If the scope stays executor loss with a surviving holder, use the existing controls around capture instead of adding a power-cycle trial.

**Assurance and status.** These are information and stale-activation counterarguments conditional on the stated recovery interface. No specific durable medium, hardware reset circuit, owner protocol or crash experiment was adopted or run. The concrete candidate has the exact surviving-holder scope stated in its control contract.
