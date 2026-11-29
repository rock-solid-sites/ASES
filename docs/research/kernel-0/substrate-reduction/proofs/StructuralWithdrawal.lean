import Std

namespace Kernel0.Substrate.StructuralWithdrawal

theorem exactLazyBoundary (base current throughout : Prop)
    (containsCurrent : throughout → current) :
    ((base ∧ throughout) ↔ (base ∧ current)) ↔ (base → current → throughout) := by
  constructor
  · intro equal hasBit enabled
    exact (equal.mpr ⟨hasBit, enabled⟩).2
  · intro noRevival
    exact ⟨fun h => ⟨h.1, containsCurrent h.2⟩, fun h => ⟨h.1, noRevival h.1 h.2⟩⟩

theorem attenuationByConjunction {Right : Type}
    (child priorParent nextParent : Right → Prop)
    (neverAdds : ∀ r, nextParent r → priorParent r) (r : Right) :
    ((child r ∧ priorParent r) ∧ nextParent r) ↔ (child r ∧ nextParent r) := by
  exact ⟨fun h => ⟨h.1.1, h.2⟩, fun h => ⟨⟨h.1, neverAdds r h.2⟩, h.2⟩⟩

theorem childAttenuationPreserves {Right : Type} (localMask parent : Right → Prop)
    (subset : ∀ r, localMask r → parent r) (r : Right) :
    (localMask r ∧ parent r) ↔ localMask r := by
  exact ⟨And.left, fun h => ⟨h, subset r h⟩⟩

-- Parent availability as a non-increasing path predicate makes earlier versions redundant.
theorem monotonePathCollapses {Cut Right : Type} (parent : Cut → Right → Prop)
    (before : Cut → Cut → Prop) (final : Cut) (r : Right)
    (isReflexiveAtFinal : before final final)
    (shrinks : ∀ earlier, before earlier final → parent final r → parent earlier r) :
    (∀ earlier, before earlier final → parent earlier r) ↔ parent final r := by
  exact ⟨fun all => all final isReflexiveAtFinal, fun enabled earlier order => shrinks earlier order enabled⟩

def retainedAfterReturn (lostStep : Bool) : Bool := true && lostStep && true

example : retainedAfterReturn false ≠ retainedAfterReturn true := by decide
example : retainedAfterReturn false ≠ (true && true) := by decide

theorem transientMaskIsDistinguishable {Right : Type} (a b : Right → Bool)
    (sameAnswers : ∀ r, retainedAfterReturn (a r) = retainedAfterReturn (b r)) : a = b := by
  funext r
  simpa [retainedAfterReturn] using sameAnswers r

#print axioms exactLazyBoundary
#print axioms attenuationByConjunction
#print axioms childAttenuationPreserves
#print axioms monotonePathCollapses
#print axioms transientMaskIsDistinguishable

end Kernel0.Substrate.StructuralWithdrawal
