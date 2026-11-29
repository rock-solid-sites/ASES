import Std.Tactic.BVDecide

namespace Kernel0.Substrate.IrreversibleStorage

theorem strictTraceLength {State : Type} (trace : Nat → State) (rank : State → Nat)
    (advances : ∀ k, rank (trace k) < rank (trace (k + 1))) (length : Nat) :
    rank (trace 0) + length ≤ rank (trace length) := by
  induction length with
  | zero => simp
  | succ count ih =>
    have further := advances count
    omega

theorem predecessorCodeMonotone {State : Type} (reaches : State → State → Prop)
    (trans : ∀ {a b c}, reaches a b → reaches b c → reaches a c)
    {old next : State} (step : reaches old next) :
    ∀ i, reaches i old → reaches i next :=
  fun _ earlier => trans earlier step

theorem predecessorCodeInjective {State : Type} (reaches : State → State → Prop)
    (refl : ∀ a, reaches a a)
    (antisymm : ∀ {a b}, reaches a b → reaches b a → a = b)
    {old next : State} (sameCode : ∀ i, reaches i old ↔ reaches i next) :
    old = next :=
  antisymm ((sameCode old).mp (refl old)) ((sameCode next).mpr (refl next))

example : (∀ before : Bool, before ≠ !before) := by decide

def weightOne (word : BitVec 3) : Bool := word == 1 || word == 2 || word == 4

theorem noFourWeightOne (a b c d : BitVec 3)
    (ha : weightOne a = true) (hb : weightOne b = true)
    (hc : weightOne c = true) (hd : weightOne d = true) :
    a = b ∨ a = c ∨ a = d ∨ b = c ∨ b = d ∨ c = d := by
  simp only [weightOne] at *
  bv_decide

def addsOnly (old new : BitVec 4) : Bool := old &&& new == old

example : ([1, 2, 4, 3] : List (BitVec 4)).all
    (fun word => addsOnly 0 word && addsOnly word 7 && word != 0 && word != 7) := by decide

example : addsOnly 7 15 ∧ (7 : BitVec 4) ≠ 15 := by decide

#print axioms strictTraceLength
#print axioms predecessorCodeMonotone
#print axioms predecessorCodeInjective
#print axioms noFourWeightOne

end Kernel0.Substrate.IrreversibleStorage
