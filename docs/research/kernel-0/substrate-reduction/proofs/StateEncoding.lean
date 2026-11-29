import Std.Tactic.BVDecide

namespace Kernel0.Substrate.StateEncoding

def mixture {Cell Value : Type} (old fresh seen : Cell → Value) : Prop :=
  ∀ cell, seen cell = old cell ∨ seen cell = fresh cell

def oneHot {Image : Type} [DecidableEq Image] (image cell : Image) : Bool :=
  decide (cell = image)

theorem oneHotSeparates {Image : Type} [DecidableEq Image] (a b c : Image)
    (mixed : mixture (oneHot a) (oneHot b) (oneHot c)) : c = a ∨ c = b := by
  simpa [oneHot] using mixed c

theorem twoHalvesMakeMixture {Cell Value : Type} (left : Cell → Bool)
    (a b c : Cell → Value)
    (sharesLeft : ∀ cell, left cell = true → c cell = a cell)
    (sharesRight : ∀ cell, left cell = false → c cell = b cell) :
    mixture a b c := by
  intro cell
  cases side : left cell
  · exact Or.inr (sharesRight cell side)
  · exact Or.inl (sharesLeft cell side)

def physical {Cell Value : Type} (old fresh : Cell → Value) (switch : Cell → Nat)
    (cut : Nat) (cell : Cell) : Value :=
  if cut < switch cell then old cell else fresh cell

theorem readIsMixture {Cell Value : Type} (old fresh : Cell → Value)
    (switch samples : Cell → Nat) :
    mixture old fresh (fun cell => physical old fresh switch (samples cell) cell) := by
  intro cell
  simp only [physical]
  split
  · exact Or.inl rfl
  · exact Or.inr rfl

theorem readOldRequiresOldAtStart {Cell Value : Type} (old fresh : Cell → Value)
    (switch samples : Cell → Nat) (start : Nat) (first : Cell)
    (changedFirst : old first ≠ fresh first)
    (earliest : ∀ cell, old cell ≠ fresh cell → switch first ≤ switch cell)
    (starts : start ≤ samples first)
    (collected : ∀ cell, physical old fresh switch (samples cell) cell = old cell) :
    ∀ cell, physical old fresh switch start cell = old cell := by
  classical
  have beforeFirst : samples first < switch first := by
    by_cases earlier : samples first < switch first
    · exact earlier
    · have same := collected first
      simp [physical, earlier] at same
      exact False.elim (changedFirst same.symm)
  intro cell
  by_cases changes : old cell = fresh cell
  · simp [physical, changes]
  · simp [physical, Nat.lt_of_lt_of_le (Nat.lt_of_le_of_lt starts beforeFirst) (earliest cell changes)]

theorem readNewRequiresNewAtEnd {Cell Value : Type} (old fresh : Cell → Value)
    (switch samples : Cell → Nat) (finish : Nat) (last : Cell)
    (changedLast : old last ≠ fresh last)
    (latest : ∀ cell, old cell ≠ fresh cell → switch cell ≤ switch last)
    (ends : samples last ≤ finish)
    (collected : ∀ cell, physical old fresh switch (samples cell) cell = fresh cell) :
    ∀ cell, physical old fresh switch finish cell = fresh cell := by
  classical
  have atLast : switch last ≤ samples last := by
    apply Nat.le_of_not_lt
    intro earlier
    have same := collected last
    simp [physical, earlier] at same
    exact changedLast same
  intro cell
  by_cases changes : old cell = fresh cell
  · simp [physical, changes]
  · have done := Nat.le_trans (latest cell changes) (Nat.le_trans atLast ends)
    simp [physical, Nat.not_lt_of_ge done]

def halfBound (n : Nat) : Nat := 2^(n / 2) + 2^((n + 1) / 2)

example : halfBound 24 < 8442 ∧ halfBound 23 < 6332 ∧ halfBound 19 < 1914 := by decide

#print axioms oneHotSeparates
#print axioms twoHalvesMakeMixture
#print axioms readIsMixture
#print axioms readOldRequiresOldAtStart
#print axioms readNewRequiresNewAtEnd

def pairCode (x y : Bool) : Fin 3 → Bool
  | 0 => x
  | 1 => y
  | _ => x != y

theorem pairParitySeparates (oldX oldY newX newY seenX seenY : Bool)
    (mixed : mixture (pairCode oldX oldY) (pairCode newX newY) (pairCode seenX seenY)) :
    (seenX = oldX ∧ seenY = oldY) ∨ (seenX = newX ∧ seenY = newY) := by
  have x := mixed 0
  have y := mixed 1
  have parity := mixed 2
  simp only [pairCode, bne] at x y parity
  cases oldX <;> cases oldY <;> cases newX <;> cases newY <;> cases seenX <;> cases seenY <;> simp_all

theorem threeCodesContainComplements (a b c : BitVec 2)
    (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    (a ^^^ b = 3) ∨ (a ^^^ c = 3) ∨ (b ^^^ c = 3) := by
  bv_decide

#print axioms pairParitySeparates
#print axioms threeCodesContainComplements

end Kernel0.Substrate.StateEncoding
