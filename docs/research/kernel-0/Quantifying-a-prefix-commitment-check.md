---
title: How strongly can a future challenge distinguish a committed prefix?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-handover-order-must-be-fixed.md
  - docs/research/kernel-0/How-many-history-witnesses-must-a-verifier-keep.md
  - docs/research/kernel-0/Selecting-discriminating-verification.md
last_updated: 2026-11-29
---

# How strongly can a future challenge distinguish a committed prefix?

The binary handover discriminator places a random input after an authoritative reply and checks whether the recorded old-work outcome follows it. A valid prefix-fixed owner can still appear to match a predictable future input. The sharp baseline depends on what the owner or verifier could actually know before the cut. [Prefix decision discriminator](When-handover-order-must-be-fixed.md)

Let Y be the later challenge value or revelation of a required profile. Let S contain all evidence that can influence the earlier choice, including shared randomness, scheduler side information and facts available to any authority that can make that choice. A width-k witness can retain at most k eligible profiles before the cut. The observed score is whether the later Y belongs to those retained profiles. For an actual effect decision with unique outcome use k=1. The score is a test of the declared temporal separation. It does not make a set of possible commitments authoritative.

For each signal value s, the best achievable success probability is given by the largest k conditional probabilities of Y given S=s, summed over those profiles and averaged over s. To see why, fixing s makes any candidate set of size k a sum of k entries of the same distribution. Choosing the largest entries maximizes it. Private randomization among choices cannot increase that maximum if its extra information about Y is already included in S. The upper bound still applies if the policy forbids particular candidates. Attainment requires that the maximizing choices all have lawful prefix witnesses.

If Y is uniform on N profiles and S has at most m possible values, a width-k witness succeeds with probability at most min(1,mk/N). For each signal and retained profile, its joint mass is at most the profile's marginal mass 1/N. There are at most mk retained pairs. A partition of the profiles into groups of at most k and a signal that identifies the group achieves certainty when mk≥N. When mk<N, marking mk profiles in m size-k groups and assigning all other profiles to any signal attains mk/N, under the same lawful-choice premise. This is the probability counterpart of the exact worst-case width lower bound. [Witness width](How-many-history-witnesses-must-a-verifier-keep.md)

## What would establish a valid comparison?

- Challenge timing must be bound to the real authority decision. A receipt published only after an outcome is already selectable does not independently certify an earlier cut.
- Independence of a fair future bit would give a 1/2 baseline for one allowed prediction when it is the whole challenge. If the input source, scheduler or proof generator exposes correlated early information, use the actual conditional distribution. Counting only the visible control fields can overstate the result.
- A one-run coincidence is expected under the bound. Repeated observations need a declared sampling and dependence model before treating frequency as a comparison. The number of accepted decisions may be smaller than the number of attempts when failures are censored or retries are reused.
- Retain actual accepted content or equivalent authorized state in the control. Merely matching later response labels cannot establish where the earlier state was fixed.

**Disposition.** Before a randomized conformance trial, record the early information boundary and its valid predictive baseline. The [Lean proof](proofs/BudgetedPrefixPrediction.lean) verifies the summed mass bound for a finite table in integer probability units on Lean 4.19.0. The exact conditional optimum is deductive. No challenge was sampled or native trial executed here.
