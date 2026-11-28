import Lean

/-! Arithmetic for an exact Hall neighborhood under arbitrary slot erasures. -/

namespace Kernel0.RobustResourceBacking

theorem arbitrary_slot_loss_threshold (required available faults : Nat)
    (nonempty : 0 < required) :
    (∀ lost, lost ≤ available → lost ≤ faults → required ≤ available - lost) ↔
      required + faults ≤ available := by
  constructor
  · intro enough
    have worst := enough (min available faults) (Nat.min_le_left ..) (Nat.min_le_right ..)
    by_cases tooMany : available ≤ faults
    · rw [Nat.min_eq_left tooMany, Nat.sub_self] at worst
      omega
    · rw [Nat.min_eq_right (by omega : faults ≤ available)] at worst
      omega
  · intro bound lost _ within
    omega

theorem dropping_the_largest_domain_matches_its_full_count
    {Domain : Type} (count : Domain → Nat) (total required : Nat)
    (largest : Domain) (dominates : ∀ domain, count domain ≤ count largest) :
    (∀ domain, required ≤ total - count domain) ↔ required ≤ total - count largest := by
  constructor
  · intro each
    exact each largest
  · intro worst domain
    have bound := dominates domain
    omega

#print axioms arbitrary_slot_loss_threshold
#print axioms dropping_the_largest_domain_matches_its_full_count

end Kernel0.RobustResourceBacking
