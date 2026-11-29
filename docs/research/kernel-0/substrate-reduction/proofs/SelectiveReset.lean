import Std

namespace Kernel0.Substrate.SelectiveReset

def fires {Signal : Type} (term active : Signal → Prop) : Prop :=
  ∀ signal, term signal → active signal

def residual {Signal : Type} (old fresh cleared : Signal → Prop) (signal : Signal) : Prop :=
  fresh signal ∨ (old signal ∧ ¬ cleared signal)

theorem stopCrossPhaseTerm {Signal : Type}
    (term old fresh cleared : Signal → Prop)
    (wasPossible : fires term (fun s => old s ∨ fresh s)) :
    ¬ fires term (residual old fresh cleared) ↔
      ∃ s, term s ∧ ¬ fresh s ∧ cleared s := by
  classical
  constructor
  · intro stopped
    apply Classical.byContradiction
    intro noBlock
    apply stopped
    intro s inTerm
    by_cases arrives : fresh s
    · exact Or.inl arrives
    · apply Or.inr
      refine ⟨(wasPossible s inTerm).resolve_right arrives, ?_⟩
      intro clearedOld
      exact noBlock ⟨s, inTerm, arrives, clearedOld⟩
  · rintro ⟨s, inTerm, absentFresh, oldCleared⟩ enabled
    rcases enabled s inTerm with arrives | ⟨_, uncleared⟩
    · exact absentFresh arrives
    · exact uncleared oldCleared

theorem acknowledgeOnlyHazards {Signal Term : Type} (clause : Term → Signal → Prop)
    (wrong : Term → Prop) (old fresh cleared : Signal → Prop) :
    (∀ t, wrong t → ¬ fires (clause t) (residual old fresh cleared)) ↔
      (∀ t, wrong t → fires (clause t) (fun s => old s ∨ fresh s) →
        ∃ s, clause t s ∧ ¬ fresh s ∧ cleared s) := by
  classical
  constructor
  · intro safe t invalid possible
    exact (stopCrossPhaseTerm (clause t) old fresh cleared possible).mp (safe t invalid)
  · intro hits t invalid
    by_cases possible : fires (clause t) (fun s => old s ∨ fresh s)
    · exact (stopCrossPhaseTerm (clause t) old fresh cleared possible).mpr
        (hits t invalid possible)
    · intro firesFromResidue
      apply possible
      intro s inClause
      rcases firesFromResidue s inClause with arrives | ⟨oldHigh, _⟩
      · exact Or.inr arrives
      · exact Or.inl oldHigh

inductive Signal
  | oldZeroX
  | zeroY
  deriving DecidableEq

def oldOrZeroTerm (s : Signal) : Prop := s = .oldZeroX ∨ s = .zeroY
def freshOrZeroTerm (s : Signal) : Prop := s = .zeroY

example : fires oldOrZeroTerm (residual oldOrZeroTerm freshOrZeroTerm freshOrZeroTerm) := by
  intro s member
  cases s <;> simp [residual, oldOrZeroTerm, freshOrZeroTerm]

example : ¬ fires oldOrZeroTerm (residual oldOrZeroTerm freshOrZeroTerm (· = .oldZeroX)) := by
  intro firesOld
  have bad := firesOld .oldZeroX (Or.inl rfl)
  simp [residual, freshOrZeroTerm] at bad

#print axioms stopCrossPhaseTerm
#print axioms acknowledgeOnlyHazards

end Kernel0.Substrate.SelectiveReset
