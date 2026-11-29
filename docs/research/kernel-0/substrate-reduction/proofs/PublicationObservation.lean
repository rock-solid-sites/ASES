import Std

namespace Kernel0.Substrate.PublicationObservation

theorem equalTagCriterion {History Cut Snapshot Tag : Type}
    (start finish : History → Cut) (read : History → Snapshot)
    (legal : History → Snapshot → Prop) (tag : Cut → Tag) :
    (∀ h, tag (start h) = tag (finish h) → legal h (read h)) ↔
    (∀ h, ¬ legal h (read h) → tag (start h) ≠ tag (finish h)) := by
  classical
  constructor
  · intro sound h bad equal
    exact bad (sound h equal)
  · intro separated h equal
    apply Classical.byContradiction
    intro contra
    exact separated h contra equal

theorem windowTagsUnique {left right period : Nat} (ordered : left ≤ right)
    (span : right - left < period) (same : left % period = right % period) :
    left = right := by
  have periodPositive : 0 < period := by omega
  have sum : left + (right - left) = right := by omega
  have castSum := Nat.add_mod left (right - left) period
  rw [sum, Nat.mod_eq_of_lt span, ← same] at castSum
  have bound := Nat.mod_lt left periodPositive
  by_cases wraps : left % period + (right - left) < period
  · rw [Nat.mod_eq_of_lt wraps] at castSum
    omega
  · have within : left % period + (right - left) - period < period := by omega
    have step : (left % period + (right - left)) % period =
        (left % period + (right - left) - period) % period := Nat.mod_eq_sub_mod (by omega)
    rw [step, Nat.mod_eq_of_lt within] at castSum
    omega

theorem hazardousEveryForwardPairForcesInjectivity {Tag : Type} (tag : Nat → Tag)
    (distinct : ∀ a b, a < b → tag a ≠ tag b) :
    ∀ a b, tag a = tag b → a = b := by
  intro a b equal
  rcases Nat.lt_trichotomy a b with forward | same | backward
  · exact False.elim (distinct a b forward equal)
  · exact same
  · exact False.elim (distinct b a backward equal.symm)

def coherentPair (image : Bool × Bool) : Prop :=
  image = (false, false) ∨ image = (true, true)

example : ¬ coherentPair (false, true) := by simp [coherentPair]
example : coherentPair (false, false) ∧ coherentPair (true, true) := by simp [coherentPair]

-- A tag budget of three cannot distinguish four cuts when every pair is hazardous.
example : ∀ a b c d : Fin 3, a = b ∨ a = c ∨ a = d ∨ b = c ∨ b = d ∨ c = d := by decide

#print axioms equalTagCriterion
#print axioms windowTagsUnique
#print axioms hazardousEveryForwardPairForcesInjectivity

end Kernel0.Substrate.PublicationObservation
