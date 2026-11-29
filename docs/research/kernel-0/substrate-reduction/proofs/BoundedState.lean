import Std

namespace Kernel0.Substrate.BoundedState

theorem parentIdentityIsDerived {Lane : Type} {active : Lane → Prop}
    (unique : ∀ a b, active a → active b → a = b)
    {bound selected : Lane} (boundLive : active bound) (selectedLive : active selected) :
    bound = selected :=
  unique bound selected boundLive selectedLive

theorem differentSurvivingRights {Mask : Type}
    (empty : Mask) (attenuated : Mask) (survives : attenuated ≠ empty) :
    (if true then empty else attenuated) ≠ (if false then empty else attenuated) := by
  simpa using Ne.symm survives

def nonemptySubsets (parent : BitVec 3) : Nat :=
  ((List.range 8).map (BitVec.ofNat 3)).countP
    (fun child => child != 0 && (child &&& ~~~parent) == 0)

def ordinaryRightStates : Nat := 2 + 7

def authorityImages (exclusive : Bool) : Nat :=
  8 * ordinaryRightStates +
  12 * if exclusive then 7 * 2 else
    ((List.range 7).map (fun mask => ordinaryRightStates + nonemptySubsets (BitVec.ofNat 3 (mask + 1)))).sum

def legalImages (coupled exclusive : Bool) : Nat :=
  1 + (if coupled then 6 else 8) * authorityImages exclusive

def reachableImages (coupled exclusive : Bool) : Nat :=
  2 + (if coupled then 6 else 8) * (authorityImages exclusive - 1)

example : (List.range 7 |>.map (fun mask => nonemptySubsets (BitVec.ofNat 3 (mask + 1)))).sum = 19 := by
  decide

example : authorityImages false = 1056 ∧ authorityImages true = 240 := by decide

example : legalImages false false = 8449 ∧ legalImages true false = 6337 ∧
    legalImages false true = 1921 := by decide

example : reachableImages false false = 8442 ∧ reachableImages true false = 6332 ∧
    reachableImages false true = 1914 := by decide

example : 2^13 < reachableImages false false ∧ reachableImages false false ≤ 2^14 := by decide
example : 2^12 < reachableImages true false ∧ reachableImages true false ≤ 2^13 := by decide
example : 2^10 < reachableImages false true ∧ reachableImages false true ≤ 2^11 := by decide

#print axioms parentIdentityIsDerived
#print axioms differentSurvivingRights

end Kernel0.Substrate.BoundedState
