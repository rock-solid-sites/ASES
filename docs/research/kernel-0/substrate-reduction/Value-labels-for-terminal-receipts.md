---
title: When stored values can identify terminal receipts
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Logical-completion-for-the-pair-holder.md
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Binding-content-outside-the-holder.md
last_updated: 2026-11-30
---

# When stored values can identify terminal receipts

The installed value can replace a separate alternating phase label on a terminal receipt if each participating value change crosses a partition of the endpoint states. More generally, a graph gives the minimum alphabet for a static value-based receipt. This tells us when a logical interface can remove phase-label state and when it needs an independent completion event or additional state.

## Fixed profile

Use the [terminal pair holder](Logical-completion-for-the-pair-holder.md), with one outstanding install per participating endpoint and an exact known predecessor at the holder. The endpoint can perform a specified subset of transitions between values in a finite set `V`. It reports a terminal result only after the current target has been installed and old effects fenced. The actual receiver sees the prior terminal label before dispatch and no older or extra changes can arrive. During the new install, the prior label can remain visible for arbitrarily long. The current result then drives the receipt’s new label. The receipt remains there until a subsequent install. The actual installed target is bound in the protected command path independently of its receipt label.

Restrict the proposed completion guard to equality between the current receipt and the expected label, after dispatch. It has no second arrival event or independent bound on terminal latency. The static encoder assigns a fixed label `f(v)` to each endpoint value, with no additional phase state at the encoder. This is the logical decision under study. The one-outstanding and actual-receiver premises are supplied by the composition, rather than obtained from the label.

## Exact criterion

Make a graph on `V` with an undirected edge between the predecessor and target of each transition that requires a new terminal receipt. Include a self-edge when an operation on an unchanged value still requires a fresh terminal effect at that endpoint. A static value label is sufficient for the equality guard precisely when the endpoints of every edge have different labels.

**Necessity.** If an eligible transition `s→t` has `f(s)=f(t)`, dispatch can be followed by the matching old receipt while the new install is still delayed. Every equality observation in such a prefix is also compatible with the new install having finished, since the visible label is the same. Any finite positive decision based only on those observations can be reproduced with the install held back. A guard that always waits avoids a false acceptance and loses the required positive case.

**Sufficiency.** For an admitted transition `s→t`, the actual receiver starts at `f(s)≠f(t)`. Only the current terminal install can make `f(t)` visible. The first matching observation therefore consumes the terminal effect for this invocation. Rearm for the next invocation only after this actual acceptance and any required independent result closure. This restores the receiver premise. The proof applies even when nonadjacent values share a label, because the protected command carries the exact target and that endpoint has at most one invocation in flight.

With no self-edge, the smallest number of labels is the graph's chromatic number. A self-edge excludes every static assignment, even with an unbounded alphabet. The graph criterion adapts the earlier [read tag](Publication-without-pausing-readers.md) and [content binding](Binding-content-outside-the-holder.md) distinction arguments to terminal equality. It counts receipt labels in this profile. It places no lower bound on independent message events, exact installed-value storage, or the whole controller's retained state.

## Consequences for the pair

| Interface | Decision |
| --- | --- |
| Separate binary destinations, participating only when changed | Each participating transition flips that bit. The two data values themselves are sufficient receipt labels, as in the existing changed-cell construction. A stutter or denial has no destination receipt requirement here. Its result still has its own protected occurrence. |
| Single endpoint containing any of the four pair values | If every distinct overwrite can occur and needs a terminal receipt, the graph is complete on four values. Four static labels are necessary and sufficient. A static parity label misses the legal transition `00→11`. Returning the bound terminal invocation or using an independent toggle can keep the receipt alphabet smaller. |
| Same-value operation that must perform a new independent effect | The self-edge defeats a static value label. Use a fresh receive event or a separate phase label attached to the current invocation. This is different from a stutter whose only new effect is the holder's attributed outcome. |
| One reused phase bit for selectively participating endpoints | The bound is local to each destination. After one X-only and then one Y-only operation, a global toggle can return to Y's old label before Y has acted. A local toggle works when initialized from the actual last receipt and changed once per participation at that endpoint. |

A protected per-endpoint toggle suffices with two phase labels for any of these value graphs, including self-edges, provided the typed request binds the selected toggle to its exact target and the actual return is consumed before reuse. It distinguishes consecutive invocations even when their data are unchanged. If two invocations can remain outstanding at that endpoint, the second expected toggle can equal the last observed label while both actual completions are still pending. No coloring or toggle provides effect retirement or transport ordering on its own.

The cheapest falsifier of a proposed static receipt is one legal transition whose predecessor and target have the same label. Hold the independently delayable target action and ask whether the current accept guard can still pass. If all edges separate, the cheapest remaining falsifier attacks the profile itself by admitting a second invocation before receiving the first terminal result, or by allowing a phase-certified receipt to arrive on a different path than the actual acceptance.

**Assurance.** This is an exact hand proof for the specified equality interface. It narrows the logical conditions under which phase-label state can be removed. It supplies no additional guarantee about a realization of the protected transport or the terminal primitive.
