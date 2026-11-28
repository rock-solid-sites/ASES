import Lean

/-! Two individually feasible future reservation batches with no common prefix choice. -/

namespace Kernel0.BranchingReservations

/-
The four slots are (early reservation, Y class). Their Z class is parity.
Each early reservation has exactly one slot in each Y class.
-/
def zClass (early yClass : Bool) : Bool :=
  if early then !yClass else yClass

def supportsY (earlyPick : Bool → Bool) : Prop :=
  earlyPick false ≠ earlyPick true

def supportsZ (earlyPick : Bool → Bool) : Prop :=
  zClass false (earlyPick false) ≠ zClass true (earlyPick true)

theorem each_future_has_an_assignment :
    (∃ earlyPick, supportsY earlyPick) ∧ (∃ earlyPick, supportsZ earlyPick) := by
  refine ⟨⟨id, ?_⟩, ⟨fun _ => false, ?_⟩⟩
  · unfold supportsY
    decide
  · unfold supportsZ zClass
    decide

theorem no_early_assignment_supports_both_futures :
    ¬ ∃ earlyPick, supportsY earlyPick ∧ supportsZ earlyPick := by
  rintro ⟨earlyPick, supportsFirst, supportsSecond⟩
  unfold supportsY at supportsFirst
  unfold supportsZ zClass at supportsSecond
  cases first : earlyPick false <;> cases second : earlyPick true <;>
    simp_all

#print axioms each_future_has_an_assignment
#print axioms no_early_assignment_supports_both_futures

end Kernel0.BranchingReservations
