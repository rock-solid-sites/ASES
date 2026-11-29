import Std

namespace Kernel0.Substrate.ConflictIndistinguishability

theorem independentSuccessConflicts {ObservationA ObservationB : Type}
    (allowsA : ObservationA → Bool) (allowsB : ObservationB → Bool)
    (aloneA togetherA : ObservationA) (aloneB togetherB : ObservationB)
    (sameA : aloneA = togetherA) (sameB : aloneB = togetherB)
    (positiveA : allowsA aloneA = true) (positiveB : allowsB aloneB = true)
    (incompatible : ¬ (allowsA togetherA = true ∧ allowsB togetherB = true)) :
    False :=
  incompatible ⟨sameA ▸ positiveA, sameB ▸ positiveB⟩

structure Work where
  x : Bool
  y : Bool

def coupledLegal (work : Work) : Bool := !(work.x && work.y)
def setX (work : Work) : Work := { work with x := true }
def setY (work : Work) : Work := { work with y := true }
def initial : Work := ⟨false, false⟩

example : coupledLegal (setX initial) ∧ coupledLegal (setY initial) := by decide

example :
    ¬ ((coupledLegal (setX initial) ∧ coupledLegal (setY (setX initial))) ∨
      (coupledLegal (setY initial) ∧ coupledLegal (setX (setY initial)))) := by decide

#print axioms independentSuccessConflicts

end Kernel0.Substrate.ConflictIndistinguishability
