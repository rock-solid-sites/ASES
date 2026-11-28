import Lean

/-! Vector allowance witnesses with probability measured in a fixed unit. -/

namespace Kernel0.PrivateAllowanceVector

inductive Walk {State : Type} (adjacent : State → State → Prop) :
    State → State → Nat → Prop where
  | self (state) : Walk adjacent state state 0
  | extend {start middle endState length} :
    adjacent start middle → Walk adjacent middle endState length →
    Walk adjacent start endState (length + 1)

theorem probability_bound_along_walk {State : Type} {adjacent : State → State → Prop}
    (probability : State → Nat) (delta : Nat)
    (privacy : ∀ {first second}, adjacent first second →
      probability first ≤ probability second + delta)
    {first last length} (connected : Walk adjacent first last length) :
    probability first ≤ probability last + length * delta := by
  induction connected with
  | self state => simp
  | extend neighbour _ ih =>
    have bound := privacy neighbour
    rw [Nat.add_mul, Nat.one_mul]
    omega

/-
A scalar marginal with headroom two forces positive allowance with probability one.
The first release has possible outputs (1,1), (1,2), (2,1), (2,2).
At the neighbor, the first coordinate is at most one and the second is positive.
-/
structure MainMass where
  oneOne : Nat
  oneTwo : Nat
  twoOne : Nat
  twoTwo : Nat

structure NeighbourMass where
  zeroOne : Nat
  zeroTwo : Nat
  oneOne : Nat
  oneTwo : Nat

theorem simultaneous_tail_optima_violate_privacy (main : MainMass)
    (neighbour : NeighbourMass)
    (mainTotal : main.oneOne + main.oneTwo + main.twoOne + main.twoTwo = 2)
    (firstTail : main.twoOne + main.twoTwo = 1)
    (secondTail : main.oneTwo + main.twoTwo = 1)
    (jointTail : main.twoTwo = 1)
    (neighbourFirstTail : neighbour.oneOne + neighbour.oneTwo = 1)
    (neighbourJointTail : neighbour.oneTwo = 1) :
    ¬ (main.oneOne + main.twoTwo ≤ neighbour.oneOne + 1) := by
  omega

#print axioms probability_bound_along_walk
#print axioms simultaneous_tail_optima_violate_privacy

end Kernel0.PrivateAllowanceVector
