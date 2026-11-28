import Lean

/-! Three locally ordered observations encode an unoriented between relation. -/

namespace Kernel0.UnknownHandoverOrder

def ProbeChain (first middle last : Nat) : Prop :=
  ∃ before after,
    (before = first ∨ before = last) ∧
    (after = first ∨ after = last) ∧
    before ≤ middle ∧ middle ≤ after

theorem probe_chain_iff_between (first middle last : Nat)
    (firstDistinct : first ≠ middle) (lastDistinct : last ≠ middle) :
    ProbeChain first middle last ↔
      (first < middle ∧ middle < last) ∨
      (last < middle ∧ middle < first) := by
  constructor
  · rintro ⟨before, after, beforeChoice, afterChoice, earlier, later⟩
    rcases beforeChoice with same | same <;> subst before <;>
      rcases afterChoice with same | same <;> subst after <;> omega
  · intro valid
    rcases valid with ⟨earlier, later⟩ | ⟨earlier, later⟩
    · exact ⟨first, last, Or.inl rfl, Or.inr rfl, Nat.le_of_lt earlier, Nat.le_of_lt later⟩
    · exact ⟨last, first, Or.inr rfl, Or.inl rfl, Nat.le_of_lt earlier, Nat.le_of_lt later⟩

#print axioms probe_chain_iff_between

end Kernel0.UnknownHandoverOrder
