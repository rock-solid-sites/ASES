import Lean

/-! What an observation-free suffix can and cannot reconcile. -/

namespace Kernel0.BlindEffectRecovery

def execute {State : Type} (steps : List (State → State)) (initial : State) : State :=
  steps.foldl (fun current step => step current) initial

theorem injective_suffix_preserves_distinction {State : Type}
    (steps : List (State → State))
    (individuallyInjective : ∀ step, step ∈ steps → ∀ {first second},
      step first = step second → first = second)
    {first second : State}
    (same : execute steps first = execute steps second) : first = second := by
  induction steps generalizing first second with
  | nil => exact same
  | cons step remaining ih =>
    have nextSame : execute remaining (step first) = execute remaining (step second) := same
    apply individuallyInjective step (List.mem_cons_self ..)
    exact ih (fun action present => individuallyInjective action
      (List.mem_cons_of_mem _ present)) nextSame

theorem an_immutable_observation_cannot_be_repaired_away {State View : Type}
    (observe : State → View) (steps : List (State → State))
    (immutable : ∀ step, step ∈ steps → ∀ state, observe (step state) = observe state)
    (state : State) : observe (execute steps state) = observe state := by
  induction steps generalizing state with
  | nil => rfl
  | cons step remaining ih =>
    change observe (execute remaining (step state)) = observe state
    exact (ih (fun action present => immutable action (List.mem_cons_of_mem _ present))
      (step state)).trans (immutable step (List.mem_cons_self ..) state)

def repair (excluded actual : Fin 3) : Option Unit :=
  if excluded = actual then none else some ()

theorem every_pair_can_be_reconciled :
    ∀ first second : Fin 3, ∃ excluded,
      repair excluded first = some () ∧ repair excluded second = some () := by
  intro first second
  have firstCases : first = 0 ∨ first = 1 ∨ first = 2 := by omega
  have secondCases : second = 0 ∨ second = 1 ∨ second = 2 := by omega
  rcases firstCases with firstValue | firstValue | firstValue <;>
    rcases secondCases with secondValue | secondValue | secondValue <;>
    subst first <;> subst second <;> unfold repair
  all_goals first
    | exact ⟨0, by decide, by decide⟩
    | exact ⟨1, by decide, by decide⟩
    | exact ⟨2, by decide, by decide⟩

theorem no_repair_is_safe_for_all_three :
    ¬ ∃ excluded : Fin 3, ∀ actual, repair excluded actual = some () := by
  rintro ⟨excluded, all⟩
  simpa [repair] using all excluded

#print axioms injective_suffix_preserves_distinction
#print axioms an_immutable_observation_cannot_be_repaired_away
#print axioms every_pair_can_be_reconciled
#print axioms no_repair_is_safe_for_all_three

end Kernel0.BlindEffectRecovery
