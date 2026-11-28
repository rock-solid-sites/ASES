import Lean

/-! What a projected state-and-reply trace can distinguish about repair authority. -/

namespace Kernel0.AttributedRejection

inductive Origin where
  | independentMaintainer | rejectedRequest
  deriving DecidableEq

structure Transition where
  beforePending : Bool
  afterPending : Bool
  rejected : Bool
  origin : Origin

def view (step : Transition) : Bool × Bool × Bool :=
  (step.beforePending, step.afterPending, step.rejected)

def respectsFrame (step : Transition) : Bool :=
  !step.rejected || step.afterPending == step.beforePending ||
    decide (step.origin = .independentMaintainer)

def autonomous : Transition := ⟨true, false, true, .independentMaintainer⟩
def requestTriggered : Transition := ⟨true, false, true, .rejectedRequest⟩

theorem observed_transition_can_hide_opposite_attribution :
    view autonomous = view requestTriggered ∧
    respectsFrame autonomous = true ∧ respectsFrame requestTriggered = false :=
  ⟨rfl, rfl, rfl⟩

theorem no_projection_only_checker_can_decide_the_frame :
    ¬ ∃ checker : (Bool × Bool × Bool) → Bool,
      ∀ step, checker (view step) = respectsFrame step := by
  rintro ⟨checker, exact⟩
  have agrees := congrArg checker
    observed_transition_can_hide_opposite_attribution.1
  rw [exact autonomous, exact requestTriggered] at agrees
  exact Bool.noConfusion agrees

theorem local_stutter_or_independent_change_suffices
    (step : Transition) (rejection : step.rejected = true) :
    respectsFrame step = true ↔
      step.afterPending = step.beforePending ∨ step.origin = .independentMaintainer := by
  simp [respectsFrame, rejection]

#print axioms observed_transition_can_hide_opposite_attribution
#print axioms no_projection_only_checker_can_decide_the_frame
#print axioms local_stutter_or_independent_change_suffices

end Kernel0.AttributedRejection
