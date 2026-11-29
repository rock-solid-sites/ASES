import Std.Tactic.BVDecide

namespace Kernel0.Substrate.ReplyOnlyView

structure Work where
  x : Bool
  y : Bool
  content : Bool

inductive Command
  | setX (bit : Bool)
  | setY (bit : Bool)
  | flipX
  | flipY
  | accept (bit : Bool)
  | resume (bit : Bool)
  | pair (x y : Bool)

def legal (coupled : Bool) (s : Work) : Bool := !(coupled && s.x && s.y)

def applicable (xPossible yPossible : Bool) : Command → Bool
  | .setX _ | .flipX | .resume _ => xPossible
  | .setY _ | .flipY => yPossible
  | .pair _ _ => xPossible && yPossible
  | .accept _ => true

def run (coupled permitted : Bool) (s : Work) (command : Command) : Work × Bool :=
  let (candidate, contentMatches) :=
    match command with
    | .setX bit => ({ s with x := bit }, true)
    | .setY bit => ({ s with y := bit }, true)
    | .flipX => ({ s with x := !s.x }, true)
    | .flipY => ({ s with y := !s.y }, true)
    | .accept bit => ({ s with content := bit }, true)
    | .resume bit => ({ s with x := bit }, bit == s.content)
    | .pair x y => ({ s with x, y }, true)
  let commit := permitted && contentMatches && legal coupled candidate
  ({ x := if commit then candidate.x else s.x,
     y := if commit then candidate.y else s.y,
     content := if commit then candidate.content else s.content }, commit)

def agrees (coupled xPossible yPossible : Bool) (a b : Work) : Bool :=
  (!(coupled && yPossible) || a.x == b.x) &&
  (!(coupled && xPossible) || a.y == b.y) &&
  (!xPossible || a.content == b.content)

theorem workStepPreserves (coupled xPossible yPossible permitted : Bool) (a b : Work)
    (command : Command) (legalA : legal coupled a = true) (legalB : legal coupled b = true)
    (permission : permitted = true → applicable xPossible yPossible command = true)
    (equalView : agrees coupled xPossible yPossible a b = true) :
    (run coupled permitted a command).2 = (run coupled permitted b command).2 ∧
    agrees coupled xPossible yPossible (run coupled permitted a command).1
      (run coupled permitted b command).1 = true := by
  cases a
  cases b
  cases command <;> simp only [applicable, legal, agrees, run] at * <;> bv_decide

theorem eraseAsAvailabilityShrinks (coupled xOld yOld xNew yNew : Bool) (a b : Work)
    (xDecreases : xNew = true → xOld = true)
    (yDecreases : yNew = true → yOld = true)
    (equalView : agrees coupled xOld yOld a b = true) :
    agrees coupled xNew yNew a b = true := by
  cases a
  cases b
  simp only [agrees] at *
  bv_decide

theorem xProbe (s : Work) : (run true true s (.setY true)).2 = !s.x := by
  cases s
  simp only [run, legal]
  bv_decide

theorem yProbe (s : Work) : (run true true s (.setX true)).2 = !s.y := by
  cases s
  simp only [run, legal]
  bv_decide

theorem contentProbe (coupled : Bool) (s : Work) :
    (run coupled true s (.resume false)).2 = !s.content := by
  cases s
  simp only [run, legal]
  bv_decide

def allIssuedShapes (rightCount : Nat) (exclusive : Bool) : Nat :=
  2^rightCount + 3 * if exclusive then (2^rightCount - 1)
    else (2^rightCount - 1) * 2^rightCount + (3^rightCount - 2^rightCount)

example : allIssuedShapes 3 false = 233 ∧ allIssuedShapes 2 false = 55 ∧
    allIssuedShapes 1 false = 11 ∧ allIssuedShapes 2 true = 13 := by decide

def independentReplies : Nat := 2 * 1056 - allIssuedShapes 2 false
def exclusiveReplies : Nat := 2 * 240 - allIssuedShapes 2 true

def coupledReplies : Nat :=
  let neither := allIssuedShapes 1 false
  let exactlyOne := allIssuedShapes 2 false - neither
  let both := allIssuedShapes 3 false - 2 * exactlyOne - neither
  let unissuedExceptInitial := 1056 - allIssuedShapes 3 false - 1
  2 + 6 * (unissuedExceptInitial + both) + 4 * exactlyOne + 2 * exactlyOne + neither

example : independentReplies = 2057 ∧ coupledReplies = 6013 ∧ exclusiveReplies = 467 := by decide
example : 2^11 < independentReplies ∧ independentReplies ≤ 2^12 := by decide
example : 2^12 < coupledReplies ∧ coupledReplies ≤ 2^13 := by decide
example : 2^8 < exclusiveReplies ∧ exclusiveReplies ≤ 2^9 := by decide

#print axioms workStepPreserves
#print axioms eraseAsAvailabilityShrinks
#print axioms xProbe
#print axioms yProbe
#print axioms contentProbe

end Kernel0.Substrate.ReplyOnlyView
