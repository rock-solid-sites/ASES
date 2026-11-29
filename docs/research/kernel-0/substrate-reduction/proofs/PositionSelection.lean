import Std

namespace Kernel0.Substrate.PositionSelection

structure Position (Lane Mask : Type) where
  selected : Option Lane
  mask : Mask
  retired : Lane → Prop

variable {Lane Mask : Type} [DecidableEq Lane]

def rights (p : Position Lane Mask) (empty : Mask) (who : Lane) : Mask :=
  if p.selected = some who then p.mask else empty

def issued (p : Position Lane Mask) (who : Lane) : Prop :=
  p.selected = some who ∨ p.retired who

def transfer (p : Position Lane Mask) (old next : Lane) : Position Lane Mask :=
  { p with selected := some next, retired := fun lane => lane = old ∨ p.retired lane }

def withdraw (p : Position Lane Mask) (old : Lane) : Position Lane Mask :=
  { p with selected := none, retired := fun lane => lane = old ∨ p.retired lane }

omit [DecidableEq Lane] in
theorem transferNoMaskWrite (p : Position Lane Mask) (old next : Lane) :
    (transfer p old next).mask = p.mask := rfl

theorem transferRights (p : Position Lane Mask) (empty : Mask) (old next who : Lane)
    (current : p.selected = some old) :
    rights (transfer p old next) empty who =
      if who = next then rights p empty old
      else if who = old then empty else rights p empty who := by
  by_cases atNext : who = next
  · subst who
    simp [rights, transfer, current]
  · by_cases atOld : who = old
    · subst who
      simp [rights, transfer, current, atNext, eq_comm]
    · simp [rights, transfer, current, atNext, atOld, Ne.symm atNext, Ne.symm atOld]

omit [DecidableEq Lane] in
theorem transferIssued (p : Position Lane Mask) (old next who : Lane)
    (current : p.selected = some old) :
    issued (transfer p old next) who ↔ issued p who ∨ who = next := by
  simp only [issued, transfer, current, Option.some.injEq]
  constructor
  · rintro (nextIsWho | oldIsWho | retired)
    · exact Or.inr nextIsWho.symm
    · exact Or.inl (Or.inl oldIsWho.symm)
    · exact Or.inl (Or.inr retired)
  · rintro ((oldIsWho | retired) | whoIsNext)
    · exact Or.inr (Or.inl oldIsWho.symm)
    · exact Or.inr (Or.inr retired)
    · exact Or.inl whoIsNext.symm

theorem withdrawRights (p : Position Lane Mask) (empty : Mask) (old who : Lane) :
    rights (withdraw p old) empty who = empty := by
  simp [rights, withdraw]

omit [DecidableEq Lane] in
theorem withdrawIssued (p : Position Lane Mask) (old who : Lane)
    (current : p.selected = some old) :
    issued (withdraw p old) who ↔ issued p who := by
  simp [issued, withdraw, current, eq_comm]

theorem anchoredRightsDisappear (p : Position Lane Mask) (empty : Mask) (old next : Lane)
    (distinct : next ≠ old) :
    rights (transfer p old next) empty old = empty := by
  simp [rights, transfer, distinct]

#print axioms transferNoMaskWrite
#print axioms transferRights
#print axioms transferIssued
#print axioms withdrawRights
#print axioms withdrawIssued
#print axioms anchoredRightsDisappear

end Kernel0.Substrate.PositionSelection
