import Lean

/-! The two-bit cancellation and independent-refresh controls. -/

namespace Kernel0.CustodyAcrossObservations

def reusedView (secret mask : Bool) : Bool × Bool :=
  (mask, Bool.xor secret mask)

def refreshedView (secret : Bool) (masks : Bool × Bool) : Bool × Bool :=
  (masks.1, Bool.xor secret masks.2)

def inverseRefresh (secret : Bool) (observation : Bool × Bool) : Bool × Bool :=
  (observation.1, Bool.xor secret observation.2)

theorem each_refreshed_view_has_one_mask_tuple (secret : Bool)
    (observation : Bool × Bool) :
    refreshedView secret (inverseRefresh secret observation) = observation ∧
    ∀ masks, refreshedView secret masks = observation →
      masks = inverseRefresh secret observation := by
  obtain ⟨seenFirst, seenSecond⟩ := observation
  constructor
  · cases secret <;> cases seenSecond <;> rfl
  · rintro ⟨firstMask, secondMask⟩ fits
    cases secret <;> cases seenSecond <;> cases secondMask <;>
      simp_all [refreshedView, inverseRefresh, Bool.xor]

theorem second_reused_marginal_has_one_mask (secret observed : Bool) :
    (reusedView secret (Bool.xor secret observed)).2 = observed ∧
    ∀ mask, (reusedView secret mask).2 = observed →
      mask = Bool.xor secret observed := by
  constructor
  · cases secret <;> cases observed <;> rfl
  · intro mask fits
    cases secret <;> cases observed <;> cases mask <;> simp_all [reusedView, Bool.xor]

theorem joint_reused_view_recovers_secret (secret mask : Bool) :
    Bool.xor (reusedView secret mask).1 (reusedView secret mask).2 = secret := by
  cases secret <;> cases mask <;> rfl

#print axioms each_refreshed_view_has_one_mask_tuple
#print axioms second_reused_marginal_has_one_mask
#print axioms joint_reused_view_recovers_secret

end Kernel0.CustodyAcrossObservations
