---
title: When can fixed logic evaluate an offer as its fields arrive?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Repeated-offers-without-a-clock.md
  - docs/research/kernel-0/substrate-reduction/Specializing-the-transition-law.md
  - docs/research/kernel-0/Minimum-revalidation-at-commit.md
last_updated: 2026-11-29
---

# When can fixed logic evaluate an offer as its fields arrive?

A finite transition law can be evaluated with fixed monotone signal paths from coherent input rails. Each output may begin to settle as soon as the visible fields force its value. This removes the requirement to wait for an unrelated field before that computation, and needs no interval measured by a clock. It still needs phase ownership along the full evaluation paths, constructive completion at the actual storage or effect, and protection of any unpublished output.

## Declare the input and output meaning first

The [direct RTL result](https://github.com/rock-solid-sites/ASES/blob/c03bf1c470e54f51c299cb3347c547eeeae0e5ce/docs/research/kernel-0/Kernel-0-Direct-RTL-Result.md) separates a fixed combinational successor function from a synchronous holder. [Commit-time revalidation](../Minimum-revalidation-at-commit.md) identifies sufficient observations over an interference closure. The [self-delimiting ingress result](Self-delimiting-offers.md) treats coherent capture at the lane. This argument applies those distinctions to computing a candidate between capture and publication, including a counterexample at the internal reset boundary.

For one computation, fix a finite domain D of legitimate complete input encodings. A complete input binds one protected offer, the correct predecessor information, and any claim-relevant profile constants. Let f be the fixed desired result or one projection of it. In a data phase each input field is initially absent and then exposes exactly one value. Fields can arrive independently. Every partial observation P considered in the proof is compatible with the same actual complete input in D. This premise comes from coherent capture, a stable predecessor (or another proven equivalent view), and phase ownership. Mapping arbitrary wire mixes to D would not establish that premise.

## Exact early output rule

For a partial observation P with at least one legal completion, an evaluator can assert result v with certainty **if and only if** every completion of P in D has f=v. A contrary completion supplies a history with the same visible result evidence and a different correct output. If all feasible completions agree, P itself is sufficient evidence. This theorem is relative to the result being asserted. A full labelled effect can require more data than one candidate bit or a denial flag.

There is a constructive monotone circuit model for any such finite domain. Give each input field value a positive rail in the current phase. For every sufficient pattern for result v, make a conjunction of its named rails. Disjoin these terms for the output rail v. Terms can be limited to inclusion-minimal sufficient patterns, or just full-input minterms if no early evaluation is needed. Once a term is true in that phase it remains true while legitimate values arrive, since its inputs only rise. No different result can be asserted on the same true input. Complete delivery supplies a matching minterm, so the corresponding output is eventually available under correct propagation. The runtime needs no instruction selection, search for implicants or proof discovery. Compile-time tables or factoring may be costly. The statement places no bound on gate count or wiring fan-out.

For example, a denied exclusive-profile delegation can be decided from the operation, origin and configured profile without closing all work-value fields. With an independent accepted-content write, neither work bit participates in the affected result. Those facts can remove a computation dependency or a replicated signal. They do not make a tentative raw opcode into a submitted offer. Exact attribution, the identity of the pending proposal and the whole actual effect still need their own evidence. If the early result is part of an encoded successor, copying a value to the selected destination is an effect step that must be completed before publication.

## External reset does not prove an internal reset

Consider a dual-rail OR gate. A zero output uses the term X₀∧Y₀; a one uses X₁∨Y₁. In the old phase x=y=0 and both zero rails have reached the relevant inputs. During return to zero, Y₀ falls promptly at the zero-term gate while X₀ remains high at an internal branch. The zero output falls. The one output was already zero. A controller that treats this output zero pattern as a complete reset can release the next phase x=1,y=0.

Let the next Y₀ arrive at the zero term while the internal old X₀ has still not cleared. The zero output can assert again, although the new phase should compute one. The new X₁ may independently be delayed to its one-term output. Every individual wire can preserve its own transition order. Observing the wrong rail before the right one is enough to mislead a consumer that acts immediately on the first output. Waiting to detect both rails after the effect cannot repair it.

A sufficient phase contract orders old-branch withdrawal before any new enabling arrival can use that branch in a positive term. It may overapproximate this by acknowledging every relevant internal transition and sink. It can also be established by a smaller set of causal acknowledgments plus a structural/fork proof, or by using non-reused effect paths. Checking all output rails alone provides no such proof. Even one stable new result at a detector cannot establish arrival at a separate effect branch without an explicit refinement of their fork. [Repeated capture](Repeated-offers-without-a-clock.md) proves why the same issue exists at lane reuse. [Sparsø's asynchronous design text](https://orbit.dtu.dk/en/publications/introduction-to-asynchronous-circuit-design/) and [Martin's delay-insensitivity limits](https://authors.library.caltech.edu/records/gwkvs-p4122) give prior art for phase and fork assumptions.

## Evidence

[MonotoneEvaluation.lean](proofs/MonotoneEvaluation.lean) proves the exact early-evidence criterion, monotone persistence, soundness for the actual input and completeness for full delivery. It checks the Boolean wrong-rail control. The internal reuse counterexample is a constructed event schedule under per-wire ordering, not a circuit execution. No false-positive tolerance for malformed phases, analog hazards, independently failed forks or reset corruption is established. The reduction moves the settling proof from an assumed global interval to protected phase and path evidence. It does not eliminate that evidence.
