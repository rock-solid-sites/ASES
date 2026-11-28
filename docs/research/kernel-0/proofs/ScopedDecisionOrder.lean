import Lean

/-! Version interval constraints as required order edges around one decision. -/

namespace Kernel0.ScopedDecisionOrder

theorem box_membership_is_cut_edges
    {Scope : Type} (phase : Scope → Nat) (install : Scope → Nat → Nat)
    (lower upper : Scope → Nat) (event : Nat)
    (counts : ∀ scope version, version ≤ phase scope ↔ install scope version < event) :
    (∀ scope, lower scope ≤ phase scope ∧ phase scope ≤ upper scope) ↔
      (∀ scope, install scope (lower scope) < event ∧
        ¬ install scope (upper scope + 1) < event) := by
  constructor
  · intro box scope
    obtain ⟨fromLower, belowUpper⟩ := box scope
    constructor
    · exact (counts scope (lower scope)).mp fromLower
    · intro installBefore
      have excess := (counts scope (upper scope + 1)).mpr installBefore
      omega
  · intro edges scope
    obtain ⟨alreadyInstalled, notYet⟩ := edges scope
    constructor
    · exact (counts scope (lower scope)).mpr alreadyInstalled
    · have noExcess : ¬ upper scope + 1 ≤ phase scope :=
        fun excess => notYet ((counts scope (upper scope + 1)).mp excess)
      omega

def exactlyOne (a b : Bool) : Prop := a ≠ b

theorem projected_constraints_can_miss_the_joint_denial :
    (∃ b, exactlyOne true b) ∧
    (∃ a, exactlyOne a true) ∧
    ¬ exactlyOne true true :=
  ⟨⟨false, by unfold exactlyOne; decide⟩, ⟨false, by unfold exactlyOne; decide⟩, by unfold exactlyOne; decide⟩

#print axioms box_membership_is_cut_edges
#print axioms projected_constraints_can_miss_the_joint_denial

end Kernel0.ScopedDecisionOrder
