import Lean

/-! Exact availability of a blocking split of irrevocable terminal votes. -/

namespace Kernel0.IrrevocableDecisionVotes

theorem blocking_partition_iff (available accept cancel : Nat)
    (acceptPositive : 0 < accept) (cancelPositive : 0 < cancel) :
    (∃ yes no, yes + no = available ∧ yes < accept ∧ no < cancel) ↔
      available ≤ accept + cancel - 2 := by
  constructor
  · rintro ⟨yes, no, total, smallYes, smallNo⟩
    omega
  · intro threshold
    let yes := min available (accept - 1)
    let no := available - yes
    refine ⟨yes, no, ?_, ?_, ?_⟩
    · have capped : yes ≤ available := Nat.min_le_left _ _
      dsimp [no]
      omega
    · have capped : yes ≤ accept - 1 := Nat.min_le_right _ _
      omega
    · by_cases enough : available ≤ accept - 1
      · simp [no, yes, Nat.min_eq_left enough, cancelPositive]
      · have least : accept - 1 ≤ available := by omega
        simp only [no, yes, Nat.min_eq_right least]
        omega

theorem safe_irrevocable_thresholds_can_stall_after_one_omission
    (voters accept cancel : Nat)
    (acceptPositive : 0 < accept) (cancelPositive : 0 < cancel)
    (intersects : voters < accept + cancel) :
    ∃ yes no, yes + no = voters - 1 ∧ yes < accept ∧ no < cancel := by
  apply (blocking_partition_iff (voters - 1) accept cancel acceptPositive cancelPositive).mpr
  omega

theorem complementary_thresholds_decide_after_all_votes
    (voters accept cancel yes no : Nat)
    (exactTotal : accept + cancel = voters + 1)
    (allVoted : yes + no = voters) :
    accept ≤ yes ∨ cancel ≤ no := by
  omega

#print axioms blocking_partition_iff
#print axioms safe_irrevocable_thresholds_can_stall_after_one_omission
#print axioms complementary_thresholds_decide_after_all_votes

end Kernel0.IrrevocableDecisionVotes
