import Lean

/-! Exact separation of eventual and bounded progress, with a ranking certificate. -/

namespace Kernel0.BoundedRecoveryProgress

def dischargedAfter (delay step : Nat) : Prop :=
  delay ≤ step

theorem every_finite_delay_completes_but_no_uniform_bound :
    (∀ delay, ∃ step, dischargedAfter delay step) ∧
    ¬ ∃ bound, ∀ delay, dischargedAfter delay bound := by
  constructor
  · intro delay
    exact ⟨delay, Nat.le_refl _⟩
  · rintro ⟨bound, universal⟩
    have later := universal (bound + 1)
    unfold dischargedAfter at later
    omega

theorem bounded_rank_decline_ends_pending
    (pending : Nat → Prop) (rank : Nat → Nat)
    (pendingEarlier : ∀ {before after}, before ≤ after → pending after → pending before)
    (declines : ∀ n, pending n → pending (n + 1) → rank (n + 1) < rank n) :
    ¬ pending (rank 0 + 1) := by
  have cumulative : ∀ n, pending n → rank n + n ≤ rank 0 := by
    intro n
    induction n with
    | zero => simp
    | succ n ih =>
      intro stillPending
      have earlier := pendingEarlier (Nat.le_succ n) stillPending
      have priorRank := ih earlier
      have nextRank := declines n earlier stillPending
      omega
  intro stillPending
  have contradictionBound := cumulative (rank 0 + 1) stillPending
  omega

#print axioms every_finite_delay_completes_but_no_uniform_bound
#print axioms bounded_rank_decline_ends_pending

end Kernel0.BoundedRecoveryProgress
