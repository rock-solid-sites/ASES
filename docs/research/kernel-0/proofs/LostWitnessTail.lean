import Lean

/-! The replayable local journal has at most one event beyond publication. -/

namespace Kernel0.LostWitnessTail

structure Counts where
  localCount : Nat
  publishedCount : Nat

inductive Reachable : Counts → Prop where
  | empty : Reachable ⟨0, 0⟩
  | append (count : Nat) (start : Reachable ⟨count, count⟩) :
    Reachable ⟨count + 1, count⟩
  | publish (count : Nat) (start : Reachable ⟨count + 1, count⟩) :
    Reachable ⟨count + 1, count + 1⟩

theorem local_suffix_has_at_most_one_event (state : Counts)
    (reachable : Reachable state) :
    state.publishedCount ≤ state.localCount ∧
      state.localCount ≤ state.publishedCount + 1 := by
  cases reachable <;> simp

theorem only_full_or_immediate_predecessor_can_have_been_published
    (state : Counts) (reachable : Reachable state) :
    state.localCount = state.publishedCount ∨
      state.localCount = state.publishedCount + 1 := by
  obtain ⟨prefixOrder, tailBound⟩ := local_suffix_has_at_most_one_event state reachable
  omega

theorem retained_length_alone_does_not_identify_publication (baseCount : Nat)
    (base : Reachable ⟨baseCount, baseCount⟩) :
    ∃ earlier later : Counts,
      Reachable earlier ∧ Reachable later ∧
      earlier.localCount = later.localCount ∧ earlier.publishedCount ≠ later.publishedCount := by
  refine ⟨⟨baseCount + 1, baseCount⟩, ⟨baseCount + 1, baseCount + 1⟩, ?_, ?_, rfl, ?_⟩
  · exact .append baseCount base
  · exact .publish baseCount (.append baseCount base)
  · exact Ne.symm (Nat.succ_ne_self baseCount)

#print axioms local_suffix_has_at_most_one_event
#print axioms only_full_or_immediate_predecessor_can_have_been_published
#print axioms retained_length_alone_does_not_identify_publication

end Kernel0.LostWitnessTail
