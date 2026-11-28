import Lean

/-!
Arithmetic obligations for safe one-sided probability bounds.
Natural numbers represent probabilities in units of a fixed denominator.
-/

namespace Kernel0.SafePrivateAllowance

theorem pure_privacy_forces_zero (probability : Nat → Nat) (factor : Nat)
    (boundary : probability 0 = 0)
    (forward : ∀ distance, probability (distance + 1) ≤ factor * probability distance) :
    ∀ distance, probability distance = 0 := by
  intro distance
  induction distance with
  | zero => exact boundary
  | succ distance earlier =>
    have next := forward distance
    rw [earlier, Nat.mul_zero] at next
    exact Nat.eq_zero_of_le_zero next

theorem additive_privacy_bounds_tail (probability : Nat → Nat) (delta ceiling : Nat)
    (boundary : probability 0 = 0)
    (valid : ∀ distance, probability distance ≤ ceiling)
    (forward : ∀ distance, probability (distance + 1) ≤ probability distance + delta) :
    ∀ distance, probability distance ≤ min ceiling (distance * delta) := by
  intro distance
  induction distance with
  | zero => simp [boundary]
  | succ distance earlier =>
    have next := forward distance
    have multiplied := (Nat.le_min.mp earlier).2
    rw [Nat.succ_mul]
    exact Nat.le_min.mpr ⟨valid _, by omega⟩

def saturated (delta ceiling distance : Nat) : Nat :=
  min ceiling (distance * delta)

theorem saturated_tail_is_feasible (delta ceiling : Nat) :
    saturated delta ceiling 0 = 0 ∧
    (∀ distance, saturated delta ceiling distance ≤ ceiling) ∧
    (∀ distance, saturated delta ceiling (distance + 1) ≤
      saturated delta ceiling distance + delta) := by
  refine ⟨by simp [saturated], fun _ => Nat.min_le_left _ _, ?_⟩
  intro distance
  unfold saturated
  rw [Nat.add_mul, Nat.one_mul]
  by_cases clipped : ceiling ≤ distance * delta
  · rw [Nat.min_eq_left clipped]
    exact Nat.le_trans (Nat.min_le_left _ _) (Nat.le_add_right _ _)
  · rw [Nat.min_eq_right (by omega : distance * delta ≤ ceiling)]
    exact Nat.min_le_right _ _

#print axioms pure_privacy_forces_zero
#print axioms additive_privacy_bounds_tail
#print axioms saturated_tail_is_feasible

end Kernel0.SafePrivateAllowance
