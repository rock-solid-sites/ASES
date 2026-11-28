import Lean

/-! A forbidden observation cannot contain a sufficient recovery observation. -/

namespace Kernel0.PrivateCustody

theorem forbidden_view_cannot_supply_exact_recovery
    {Secret View Ready : Type}
    (possible : Secret → View → Prop) (toReady : View → Ready)
    (recover : Ready → Secret)
    (privacy : ∀ first second view, possible first view ↔ possible second view)
    (exact : ∀ secret view, possible secret view → recover (toReady view) = secret)
    {first second : Secret} (different : first ≠ second)
    (someFirst : ∃ view, possible first view) : False := by
  obtain ⟨view, firstPossible⟩ := someFirst
  have secondPossible := (privacy first second view).mp firstPossible
  exact different ((exact first view firstPossible).symm.trans (exact second view secondPossible))

theorem threshold_interval_nonempty (domains privateCount erase replace : Nat) :
    (∃ reconstruction, privateCount < reconstruction ∧
      reconstruction + erase + 2 * replace ≤ domains) ↔
      privateCount + erase + 2 * replace < domains := by
  constructor
  · rintro ⟨reconstruction, larger, enough⟩
    omega
  · intro enough
    exact ⟨privateCount + 1, by omega, by omega⟩

#print axioms forbidden_view_cannot_supply_exact_recovery
#print axioms threshold_interval_nonempty

end Kernel0.PrivateCustody
