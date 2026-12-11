# Kernel-0 route refinement check

**Admission disposition: READY for owner classification and exact-revision approval.** This registration supports the G3 decision for the guarded continuing-owner candidate. It compares an origin-preserving guard and a guarded structural route at the effect decision, including when an earlier capture or recovered selection becomes stale. The proposed verification is a local deterministic check. Owner classification and approval are pending.

## Decision and necessity

Reuse the fixed-ingress SAT/RTL result at `ac9d128e984dddecbbf08c810a9cfc53e9754ac9` and the single-position replacement and selective-eligibility Lean proofs at `257442250820bc56941873b929e5f0bbe50da3d1`. Their original statements remain intact. This check asks whether the two representations give the same decision on all modeled scoped offers while admitting both W6 orders and preserving the untouched position. It also checks exact historical observation separately. The historical proofs and source comparison do not check this combined finite discriminator.

The cheapest check is one run of the exact small SMT input. A matching output confirms the bounded logical obligation only. A failed equivalence or missing positive case returns a counterexample obligation to G2. An error, unknown result or tool identity mismatch is inconclusive and halts this registration.

## Frozen inputs

- Candidate source parent `257442250820bc56941873b929e5f0bbe50da3d1`, proposed document commit `87c9b785063488e1b8fb7cff108e1f64d782bd0f`. The source artifact and versioned inputs are local pending authorized checkpoint publication.
- [SMT input](./kernel0-route-refinement.smt2), SHA-256 `f77e744fe171a5d33994f886dc6e41788cd255955b1dbb1d4988d260ed3e0556`.
- Unchanged existing library driver `tools/researcher-harness/qualification/z3_replay.py` at `a40e4c142f88db0ef6196e9870f52d77633df2c8`, Git blob `c7bd006030c15389fe18ecbc254980837c3d4999`, SHA-256 `cde54b55759ad6ebddef628776e3c03784f9191be048c5e9ec31405a258f1c18`.
- Installed `/lib/x86_64-linux-gnu/libz3.so.4`, byte-verified SHA-256 `7accc397d4ac387468b09489bdaff9d82bfac4ca6a7e339b8fbb2167edf9c1c0`. The retained qualification reports Z3 `4.13.3.0` for that blob. Capture the actual runtime version with the receipt.
- Bound two positions, three successive tenures at P, one original bearer at Q, a single offer, equivalent or altered carried origin, an ingress cut, a current effect cut, a recovered cut and retained accepted-key status. Contrasting structures are encoded as explicit conjunctions. Full durability, dispatch, external parts, key reclamation, native route isolation and independent solver agreement remain separate obligations.

## Acceptance and stop

Read eleven ordered results. Cases 1, 2 and 10 must be `unsat` and all other cases must be `sat`. Cases 1 and 2 compare faithful retained origin and effect-cut route retirement against the finite reference. Cases 3–6 permit stale admission, erased origin, an old path left open and stale recovered selection respectively. Cases 7–9 witness X before replacement, Y after replacement and Q with original authority. Case 10 excludes a fresh append from exact historical observation. Case 11 witnesses an authorized old lookup after two replacements. The expected results are reasoned expectations and have not been executed.

One unprivileged process on this Codex Cloud environment using the exact input and driver, with the driver's five-second solver timeout and a 15-second outer wall bound. Capture actual input/library/driver identities, stdout/stderr, return code and elapsed time. Stop after the one attempt. No native fixture, network call, other solver, package installation, provider, retry or external job is included in this envelope. Store results in the current local task workspace and use the existing WNASES-36 and authorized Research Console checkpoint as applicable. Independent replay and acceptance of the full composed specification are separate.
