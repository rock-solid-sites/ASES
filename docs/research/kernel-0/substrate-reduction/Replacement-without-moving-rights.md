---
title: Can replacement leave the rights mask where it is?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Retained-information-in-the-bounded-model.md
  - docs/research/kernel-0/substrate-reduction/Withdrawal-without-descendant-writes.md
  - docs/research/kernel-0/substrate-reduction/Irreversible-issuance.md
last_updated: 2026-11-29
---

# Can replacement leave the rights mask where it is?

In the bounded transition law, a left-lane replacement preserves its rights exactly and transfers exclusive use to a fresh lane. Store the mask at the position and let one protected selector determine which lane can exercise it. Replacement then needs no permission-mask write at all. A dependent child can be disabled without an eager update if it remains bound to the old lane rather than following the selector.

## Construct the exact projection

The pinned [direct RTL step](https://github.com/rock-solid-sites/ASES/blob/c03bf1c470e54f51c299cb3347c547eeeae0e5ce/docs/research/kernel-0/direct-rtl/kernel0.v) stores a rights mask for each lane, clears the old mask and copies it to the replacement. The [bounded-state count](Retained-information-in-the-bounded-model.md) already shows that at most one of a0, a1 and a2 needs a nonzero mask. Now use that representation to remove an effect computation.

For the fixed left position, retain one selection L, one mask M, and the spent set for inactive labels. L is absent or one of the three lanes. Decode the rights of every lane a by

```text
rights(a) = M if L = a, else zero
issued(a) = (L = a) or (a is retired)
```

A stale physical value for M can remain when L is absent, because the projection and every protected use have zero effective rights until a valid grant writes a new M. Otherwise M is nonzero. The availability and correctness of the protected projection remain part of the observation contract.

A grant requires vacancy and an unissued target, and installs the specified mask with its selected lane. The active lane need not also have its issued flag written because selection supplies that part of the projection. Applying a nonzero restriction writes M once, with the normal subset guard. Restriction to zero clears L and records retirement of the old lane. No zeroing of M is needed to preserve the observable state. On replacement, change L from old to new and record old as retired. M stays fixed. Decoding immediately gives zero old rights and the whole old mask as the new rights, and preserves the fact that old was issued. It also observes new as issued. This is the same whole transition at the catalog boundary, including explicit denial when the guard fails. It applies to any fixed number of potential lane identities if only one may occupy the position and replacement preserves the mask.

When a3 is independent, its mask ignores L. When it is delegated, bind its local gate to the exact old lane when it is delegated. An anchored lane loses access to M at replacement. The child's effective intersection becomes zero, its current parent is absent in the decoded view, and its local one-time issuance information persists. No child mask or child-link write is necessary to replace the left lane. Anchoring to the **position mask itself** would leave the child enabled after replacement and violate the reference law. The [withdrawal result](Withdrawal-without-descendant-writes.md) gives the precise condition for using the lazy mask across other changes.

## What must remain protected

This construction removes a mask copy, an old-mask clear and the dependent cascade on replacement. It removes no needed ability to distinguish which old lane was spent. Under the exact pinned law, changing the selector and declaring the retirement must appear as one whole use/observation cut. Otherwise a later manager could see the old lane as available even after the new one is effective. A selector glitch that enables old and new together breaks the same obligation. The [local publication construction](Event-driven-boundary.md) is one event-level way to hide that interval. Per-lane physical gating and the complete paths to the effect remain assumptions until refined.

Nonzero M must be established when selection can enable it. A new grant must overwrite any inert old M before publishing the selected lane. No data-dependent correctness from an external copier is necessary during replacement. Continued equality of effective rights follows from leaving a protected value in place. Authority is still checked at the actual protected effect. A cached authorization that was valid for the old selection cannot be accepted later merely because the numerical rights mask remains identical.

[PositionSelection.lean](proofs/PositionSelection.lean) proves preservation of the mask, the complete rights and issued projections on transfer and retirement, and loss of an old anchored lane's rights after transfer. This is a representation and transition proof. It does not measure physical gates, prove reset or selector integrity, or exercise any existing implementation.
