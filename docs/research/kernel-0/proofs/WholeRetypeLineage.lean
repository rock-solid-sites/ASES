import Lean

/-! One immutable backing unit, a changing representation, and no old-use revival. -/

namespace Kernel0.WholeRetypeLineage

structure Slot (Kind : Type) where
  generation : Nat
  kind : Option Kind

inductive Move {Kind : Type} : Slot Kind → Slot Kind → Prop where
  | retype (generation : Nat) (old next : Kind) :
    Move ⟨generation, some old⟩ ⟨generation + 1, some next⟩
  | consume (generation : Nat) (old : Kind) :
    Move ⟨generation, some old⟩ ⟨generation + 1, none⟩
  | preserve (slot : Slot Kind) : Move slot slot

inductive Follows {Kind : Type} : Slot Kind → Slot Kind → Prop where
  | self (slot : Slot Kind) : Follows slot slot
  | more {before middle after} : Move before middle → Follows middle after → Follows before after

def eligible {Kind : Type} (slot : Slot Kind) (generation : Nat) (kind : Kind) : Prop :=
  slot.generation = generation ∧ slot.kind = some kind

theorem generations_do_not_go_back {Kind : Type} {first last : Slot Kind}
    (history : Follows first last) : first.generation ≤ last.generation := by
  induction history with
  | self _ => exact Nat.le_refl _
  | more transition _ ih =>
    cases transition <;> simp_all <;> omega

theorem spent_resource_stays_empty {Kind : Type} {first last : Slot Kind}
    (consumed : first.kind = none) (history : Follows first last) :
    last.kind = none := by
  induction history with
  | self _ => exact consumed
  | more transition _ ih =>
    cases transition with
    | preserve _ => exact ih consumed
    | retype _ _ _ => contradiction
    | consume _ _ => contradiction

theorem prior_eligibility_cannot_revive {Kind : Type} {first last : Slot Kind}
    (history : Follows first last) (before : Nat) (oldKind : Kind)
    (retired : before < first.generation) :
    ¬ eligible last before oldKind := by
  intro approval
  have neverRewinds := generations_do_not_go_back history
  have same := approval.1
  omega

theorem same_kind_after_two_retypings_does_not_reauthorize :
    Follows (⟨0, some true⟩ : Slot Bool) ⟨2, some true⟩ ∧
      ¬ eligible (⟨2, some true⟩ : Slot Bool) 0 true := by
  constructor
  · exact .more (.retype 0 true false) (.more (.retype 1 false true) (.self _))
  · rintro ⟨same, _⟩
    contradiction

#print axioms generations_do_not_go_back
#print axioms spent_resource_stays_empty
#print axioms prior_eligibility_cannot_revive
#print axioms same_kind_after_two_retypings_does_not_reauthorize

end Kernel0.WholeRetypeLineage
