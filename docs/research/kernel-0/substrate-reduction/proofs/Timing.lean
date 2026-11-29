import Std

namespace Kernel0.Substrate.Timing

theorem exactObservationFactor {Situation Observation Outcome : Type}
    (observe : Situation → Observation) (result : Situation → Outcome) :
    (∃ decide : Observation → Option Outcome,
      ∀ s, decide (observe s) = some (result s)) ↔
    (∀ a b, observe a = observe b → result a = result b) := by
  classical
  constructor
  · rintro ⟨decide, correct⟩ a b equal
    exact Option.some.inj ((correct a).symm.trans (equal ▸ correct b))
  · intro agree
    let decide : Observation → Option Outcome := fun value =>
      if witness : ∃ s, observe s = value
      then some (result (Classical.choose witness))
      else none
    refine ⟨decide, ?_⟩
    intro s
    unfold decide
    split
    · rename_i witness
      exact congrArg some (agree _ _ (Classical.choose_spec witness))
    · rename_i absent
      exact False.elim (absent ⟨s, rfl⟩)

theorem commonOutcomeNecessary {Situation Observation Outcome : Type}
    (observe : Situation → Observation) (allows : Situation → Outcome → Prop)
    (decide : Observation → Outcome) (correct : ∀ s, allows s (decide (observe s)))
    (o : Observation) : ∃ outcome, ∀ s, observe s = o → allows s outcome := by
  exact ⟨decide o, fun s equal => equal ▸ correct s⟩

theorem cycleImpossible {Event : Type} (before : Event → Event → Prop)
    (transitive : ∀ {a b c}, before a b → before b c → before a c)
    (irreflexive : ∀ a, ¬ before a a)
    {a b c : Event} (ac : before a c) (cb : before c b) (ba : before b a) :
    False :=
  irreflexive a (transitive ac (transitive cb ba))

-- Ranks for (A,B,C) in the three two-edge controls.
example : (0 : Nat) < 1 ∧ (1 : Nat) < 2 := by decide
example : ∃ a b c : Nat, a < c ∧ c < b := ⟨0, 2, 1, by decide, by decide⟩
example : ∃ a b c : Nat, c < b ∧ b < a := ⟨2, 1, 0, by decide, by decide⟩
example : ∃ a b c : Nat, b < a ∧ a < c := ⟨1, 0, 2, by decide, by decide⟩

#print axioms exactObservationFactor
#print axioms commonOutcomeNecessary
#print axioms cycleImpossible

end Kernel0.Substrate.Timing
