---
title: Retaining settlement evidence at separate owners
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Acquiring-settlement-evidence-without-losing-the-choice.md
  - docs/research/kernel-0/Recovery-with-several-legal-outcomes.md
  - docs/research/kernel-0/Binding-receipts-to-parts-of-a-plan.md
  - docs/research/kernel-0/How-much-currentness-must-survive.md
last_updated: 2026-12-01
---

# Retaining settlement evidence at separate owners

The smallest joint observation of a settled obligation can require more retained information when each owner must summarize its part independently. For a fixed historical count, separate owners can each need one bit even though a joint encoder needs only enough values for the possible counts. The choice of where evidence is captured affects the information lower bound.

## Which local summaries suffice?

Fix the accepted obligation, exact meaning of its old part identities and feasible histories $h$. Before local retirement, owner $i$ can observe $x_i(h)$ and retain one authenticated symbol $e_i(x_i(h))$. Its encoder is fixed for the profile. Each owner gets its own observation and approved static context. There is no exchange of unretained observations during encoding. The collector later obtains those symbols and additional qualified evidence $p$. Fix the feasible pairs $(h,p)$ and the family $L(h,p)$ of lawful terminal outcomes for each pair.

The [single-encoder result](Recovery-with-several-legal-outcomes.md) gives the common-outcome condition. Apply it to the tuple of locally computable symbols. For each observed pair of a symbol tuple and $p$, collect all feasible histories that could give that pair. The collector can decide exactly when the intersection of their lawful outcome families is nonempty. Equivalently, for every minimal group of histories with a common feasible $p$ and no common outcome, at least one owner must assign different symbols within that group. If all owners are constant on it, the collector receives identical evidence and has no lawful answer. If every such group is distinguished, each reachable observation has a common outcome and defines a decoder.

This is a joint condition on the local encoders. One owner can supply the distinction for another when the reachable histories correlate their observations and the stated policy permits using that evidence. If every owner has the same observation throughout an incompatible group, even retaining all the local inputs leaves that group unresolved. The collector needs a further qualified observation or a different contract. [Static validation of independently substitutable receipts](Binding-receipts-to-parts-of-a-plan.md) uses a different premise, where a particular incompatible receipt may reach one position alongside genuine current receipts at all others.

## Exact coordinate summaries on a full product

Suppose every tuple of local observations is feasible with every allowed $p$, and a single required result $f(x_1,\ldots,x_n,p)$ is determined by those inputs. For owner $i$, two local values are equivalent iff they give the same result in every common context of the other coordinates and $p$. The exact minimum alphabet for that owner is the number of its equivalence classes.

To prove necessity, let two nonequivalent values share a retained symbol. The context witnessing their different required answers fixes all the other owners' observations and $p$. The collector then receives identical inputs for distinct answers. For sufficiency, retain each local equivalence class. Given two tuples with the same classes and $p$, replace one coordinate at a time. The intermediate tuples are feasible by the full-product premise, and each replacement preserves $f$ by the class definition. Thus the decoder is well-defined even after every owner has retired its original detail.

With correlated histories the substitution proof can fail. Consider two owners with only the feasible inputs $00$ and $11$, and a required result equal to the first bit. There is no pair differing at a single coordinate. Yet a constant symbol from both owners is ambiguous. Retaining the bit at either one is sufficient for the stated profile. Use the feasible-group criterion in this case.

## A historical count and its cost

Take $n$ separately held final bits recording whether each part applied. All old routes are closed and all bit vectors are feasible. The only required historical result is the number of applied parts. At each owner, fix all other parts and vary its bit. The exact count changes. Each separate encoder therefore needs two values, and retaining each bit attains the bound. A joint observer able to capture a trustworthy count before retirement needs exactly $n+1$ values. The lower bound in the first comparison depends on local observation and separate encoding. A trusted derived aggregate changes that boundary.

The count describes one historical projection. Use of a projected receipt for fresh effects, retry of an old identity, or a current joint settlement still needs the pertinent protected authority and evidence. In particular, comparing exact settlement plans across worlds with the same count can require the named part distinctions. [Common exact selections](Selecting-a-partial-settlement-under-uncertainty.md)

## Scope and verification

These hand deductions concern static retention after a fixed cut. They assume exact scope binding and qualified custody of the selected evidence, and they impose no special kernel object or transport. The cheapest lower-bound control holds the other owners' saved data and the later query constant while varying one feasible local bit. The correlated positive control makes the same distinction available from a different surviving owner. Further progress requires checking whether local decisions over **overlapping** parts can consume their retained evidence consistently with one common choice.
