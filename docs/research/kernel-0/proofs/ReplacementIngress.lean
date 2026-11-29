import Lean

/-! Required execution discrimination at a protected Work Unit effect. -/

namespace Kernel0.ReplacementIngress

theorem erased_origin_cannot_distinguish_replacement
    {Execution Envelope : Type} (normalized : Execution → Envelope)
    (decideUse : Envelope → Bool) {outgoing successor : Execution}
    (sameInput : normalized outgoing = normalized successor) :
    ¬ (decideUse (normalized outgoing) = false ∧
      decideUse (normalized successor) = true) := by
  rintro ⟨refused, allowed⟩
  rw [sameInput, allowed] at refused
  contradiction

structure Position (Execution Content : Type) where
  current : Execution
  contents : List Content

def replace {Execution Content : Type} (view : Position Execution Content)
    (successor : Execution) : Position Execution Content :=
  { view with current := successor }

def append {Execution Content : Type} [DecidableEq Execution]
    (view : Position Execution Content) (authenticated : Execution)
    (content : Content) : Option (Position Execution Content) :=
  if authenticated = view.current then
    some { view with contents := view.contents ++ [content] } else none

theorem append_before_replacement_is_retained
    {Execution Content : Type} [DecidableEq Execution]
    (state : Position Execution Content) (successor : Execution) (content : Content) :
    ∃ admitted, append state state.current content = some admitted ∧
      (replace admitted successor).contents = state.contents ++ [content] := by
  refine ⟨{ state with contents := state.contents ++ [content] }, ?_, rfl⟩
  simp [append]

theorem replacement_refuses_outgoing_and_allows_successor
    {Execution Content : Type} [DecidableEq Execution]
    (state : Position Execution Content) (successor : Execution) (content : Content)
    (distinct : state.current ≠ successor) :
    append (replace state successor) state.current content = none ∧
      ∃ admitted, append (replace state successor) successor content = some admitted ∧
        admitted.contents = state.contents ++ [content] := by
  constructor
  · simp [append, replace, distinct]
  · refine ⟨{ current := successor, contents := state.contents ++ [content] }, ?_, rfl⟩
    simp [append, replace]

#print axioms erased_origin_cannot_distinguish_replacement
#print axioms append_before_replacement_is_retained
#print axioms replacement_refuses_outgoing_and_allows_successor

end Kernel0.ReplacementIngress
