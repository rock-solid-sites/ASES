import Std

namespace Kernel0.Substrate.StableResolution

def goodFor {State Reply : Type} (resolve : State → Reply × State)
    (reply : Reply) (applyPatch : State → State) (state : State) : Prop :=
  resolve state = (reply, applyPatch state)

def permanent {State : Type} (canReach : State → State → Prop)
    (chosen : State → Prop) (state : State) : Prop :=
  ∀ future, canReach state future → chosen future

theorem remainsPermanent {State : Type} (canReach : State → State → Prop)
    (trans : ∀ {a b c}, canReach a b → canReach b c → canReach a c)
    (chosen : State → Prop) {initial intermediate : State}
    (stable : permanent canReach chosen initial) (advanced : canReach initial intermediate) :
    permanent canReach chosen intermediate :=
  fun future further => stable future (trans advanced further)

theorem currentStillMatches {State : Type} (canReach : State → State → Prop)
    (refl : ∀ s, canReach s s) (chosen : State → Prop) {initial : State}
    (stable : permanent canReach chosen initial) : chosen initial :=
  stable initial (refl initial)

theorem greatestStableRegion {State : Type} (canReach : State → State → Prop)
    (chosen usable : State → Prop)
    (correct : ∀ s, usable s → chosen s)
    (closed : ∀ {a b}, usable a → canReach a b → usable b)
    {initial : State} (starts : usable initial) :
    permanent canReach chosen initial :=
  fun future advanced => correct future (closed starts advanced)

theorem combineStablePremises {State : Type} (canReach : State → State → Prop)
    (first second : State → Prop) {a b effect : State}
    (firstStable : permanent canReach first a) (secondStable : permanent canReach second b)
    (firstBefore : canReach a effect) (secondBefore : canReach b effect) :
    first effect ∧ second effect :=
  ⟨firstStable effect firstBefore, secondStable effect secondBefore⟩

theorem retiredRightStaysAbsent {State : Type} {canReach : State → State → Prop}
    (permits : State → Prop) (initial : State)
    (shrinks : ∀ future, canReach initial future → permits future → permits initial)
    (alreadyAbsent : ¬ permits initial) :
    permanent canReach (fun s => ¬ permits s) initial :=
  fun future advanced nowPermits => alreadyAbsent (shrinks future advanced nowPermits)

#print axioms remainsPermanent
#print axioms greatestStableRegion
#print axioms combineStablePremises
#print axioms retiredRightStaysAbsent

end Kernel0.Substrate.StableResolution
