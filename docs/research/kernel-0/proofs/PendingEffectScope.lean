import Lean

/-! An independent disposition can commute with every possible repair. -/

namespace Kernel0.PendingEffectScope

variable {Candidate Evidence : Type}

def disposition (dispose : Candidate → Option Candidate)
    (state : Candidate × Evidence) : Option (Candidate × Evidence) :=
  (dispose state.1).map fun next => (next, state.2)

def resolution (resolve : Evidence → Option Evidence)
    (state : Candidate × Evidence) : Option (Candidate × Evidence) :=
  (resolve state.2).map fun next => (state.1, next)

theorem disposition_preserves_every_compatible_evidence
    (dispose : Candidate → Option Candidate) (candidate successor : Candidate)
    (step : dispose candidate = some successor) :
    ∀ evidence : Evidence,
      disposition dispose (candidate, evidence) = some (successor, evidence) := by
  intro evidence
  simp [disposition, step]

theorem independent_partial_operations_commute
    (dispose : Candidate → Option Candidate) (resolve : Evidence → Option Evidence)
    (state : Candidate × Evidence) :
    (disposition dispose state).bind (resolution resolve) =
      (resolution resolve state).bind (disposition dispose) := by
  rcases state with ⟨candidate, evidence⟩
  cases hc : dispose candidate <;> cases he : resolve evidence <;>
    simp [disposition, resolution, hc, he]

theorem disposition_preserves_factored_invariant
    (dispose : Candidate → Option Candidate)
    (candidateInvariant : Candidate → Prop) (evidenceInvariant : Evidence → Prop)
    (candidate successor : Candidate) (evidence : Evidence)
    (step : dispose candidate = some successor)
    (safe : ∀ before after, dispose before = some after →
      candidateInvariant before → candidateInvariant after)
    (initial : candidateInvariant candidate ∧ evidenceInvariant evidence) :
    disposition dispose (candidate, evidence) = some (successor, evidence) ∧
      (candidateInvariant successor ∧ evidenceInvariant evidence) :=
  ⟨disposition_preserves_every_compatible_evidence dispose candidate successor step evidence,
    safe candidate successor step initial.1, initial.2⟩

#print axioms disposition_preserves_every_compatible_evidence
#print axioms independent_partial_operations_commute
#print axioms disposition_preserves_factored_invariant

end Kernel0.PendingEffectScope
