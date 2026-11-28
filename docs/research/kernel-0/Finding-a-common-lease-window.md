---
title: When can separate leases authorize the same effect?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-a-lease-can-replace-a-fence.md
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
last_updated: 2026-11-29
---

# When can separate leases authorize the same effect?

A protected effect may need multiple independently issued grants to be live together. Each issuer can have a valid local lease and the leases can overlap in the actual world, yet the caller may lack evidence of a safe time to commit. Relative clock evidence can certify more than uncorrelated clock-error budgets. This analysis fixes the clock model and distinguishes two different promises about overlap. [Expiry as a fence](When-a-lease-can-replace-a-fence.md)

## Exact uniform commit window

Fix a clock cohort at the effect. All clocks advance at the same trusted rate and have unknown fixed offsets for the interval in question. Let c be the effect coordinator's clock reading at the authoritative decision and Δᵢ the reading of issuer i minus that of the coordinator at the same real instant. Lease i is live exactly when aᵢ≤c+Δᵢ<bᵢ. Assume these time windows, identities and other approval conditions are correct and persist through the declared fault.

Let Lᵢ and Uᵢ be the lowest and highest Δᵢ allowed by the trustworthy comparison evidence, and assume the endpoints are attained. A timestamp that makes **every** required lease live in **every** possible clock world exists exactly in the half-open window

```
[ max_i(a_i - L_i), min_i(b_i - U_i) ).
```

The endpoint statements follow by minimizing the left-side clock reading and maximizing the right-side one. To refute a timestamp outside the window, use a possible world attaining the violated lease's extremum. The extrema need not occur simultaneously in a single clock world for this argument. A timestamp inside the window must still be realized at the actual effect boundary. A preflight read followed by an unconstrained delay does not bind the effect to the verified window.

## Computing exact relative bounds

Translate an observation Δⱼ−Δᵢ≤w into an edge i→j with weight w, and reverse an inequality to express a lower bound. The coordinator is vertex 0 and Δ₀=0 after normalization. Assume the finite graph of constraints is consistent and strongly connected, so differences have finite bounds in both directions. The exact upper bound on Δⱼ−Δᵢ is the directed shortest-path length d(i,j). Every path yields a bound by addition. Tightness follows by assigning each vertex v the value d(i,v), which satisfies every edge by the shortest-path inequalities, then subtracting the value at vertex 0 from all coordinates. A negative cycle proves inconsistency of the evidence, and is not grounds to accept a lease. [Dechter, Meiri and Pearl, *Temporal Constraint Networks*](https://doi.org/10.1016/0004-3702(91)90006-6)

Consequently use Lᵢ=−d(i,0) and Uᵢ=d(0,i) for the uniform window. Several comparisons on trusted paths can bound relative readings more tightly than summing independent absolute clock-error budgets. The result does not combine observations gathered under incompatible cohorts, uncontrolled drift or rollback.

## Guaranteed overlap in the actual world is weaker

Ask instead whether, in every possible clock world, there exists *some* real time when all leases are live. This can be useful if a later event will reveal enough evidence to choose that time. In one world the answer is yes iff each interval start aᵢ−Δᵢ is strictly below every interval end bⱼ−Δⱼ. Under the same difference evidence, overlap in every world is thus equivalent to

```
d(i,j) < b_j - a_i    for all required i,j.
```

The exactness argument uses the attainment of each shortest-path bound. For example two issuers can share the same local window [0,1) and have the same unknown offset, either +2 or −2 relative to the coordinator. Their windows overlap in both possible worlds. At the coordinator the possible common windows are [−2,−1) and [2,3), so it has no one timestamp safe under both. Synchronized issuers and a synchronized committing observer are different premises.

**Disposition.** Use a joint clock-evidence check when one effect requires several time-scoped grants. An honest but expired lease, a true overlap that the caller cannot locate, and a verified commit inside the common window are separate claims. Mark which clock facts survive owner restore and exactly where time is sampled; another native investigation still needs the chosen effect contract and its own admission.

## Mechanized obligations

The [Lean proof](proofs/JointLeaseWindow.lean) checks the exact uniform bounds with attained endpoints, the pairwise start/end test for overlapping half-open windows, and the two-world separation. Run `lean docs/research/kernel-0/proofs/JointLeaseWindow.lean` on Lean 4.19.0. The shortest-path derivation and real clock correspondence are separate.
