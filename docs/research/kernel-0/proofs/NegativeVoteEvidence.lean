import Lean

/-! Exact negative evidence in a fixed threshold vote profile. -/

namespace Kernel0.NegativeVoteEvidence

theorem enough_never_voted_iff_no_historical_threshold
    (voters threshold neverVoted : Nat) (within : neverVoted ≤ voters) :
    (∀ oldVotes, oldVotes ≤ voters - neverVoted → oldVotes < threshold) ↔
      voters < threshold + neverVoted := by
  constructor
  · intro every
    have atMaximum := every (voters - neverVoted) (Nat.le_refl _)
    omega
  · intro enough oldVotes bounded
    omega

structure Gate where
  futureDisabled : Bool
  previouslyGranted : Bool

def wasEverPossible (gate : Gate) : Bool :=
  gate.previouslyGranted

theorem same_future_closure_allows_different_past_grants :
    ∃ old new : Gate, old.futureDisabled = true ∧ new.futureDisabled = true ∧
      old.futureDisabled = new.futureDisabled ∧
      wasEverPossible old ≠ wasEverPossible new := by
  exact ⟨⟨true, false⟩, ⟨true, true⟩, rfl, rfl, rfl, by decide⟩

#print axioms enough_never_voted_iff_no_historical_threshold
#print axioms same_future_closure_allows_different_past_grants

end Kernel0.NegativeVoteEvidence
