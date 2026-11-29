import Std.Tactic.BVDecide

namespace Kernel0.Substrate.InvariantSpecialization

/-- The model's legal-state fields, with the parent encoded as in direct RTL. -/
structure Image where
  established : Bool
  x : Bool
  y : Bool
  content : Bool
  issued : BitVec 4
  r0 : BitVec 3
  r1 : BitVec 3
  r2 : BitVec 3
  r3 : BitVec 3
  parent : BitVec 2

def rights (s : Image) (lane : BitVec 2) : BitVec 3 :=
  if lane == 0 then s.r0 else if lane == 1 then s.r1 else if lane == 2 then s.r2 else s.r3

def writeRights (s : Image) (lane : BitVec 2) (value : BitVec 3) : Image :=
  if lane == 0 then { s with r0 := value }
  else if lane == 1 then { s with r1 := value }
  else if lane == 2 then { s with r2 := value }
  else { s with r3 := value }

def issued (s : Image) (lane : BitVec 2) : Bool :=
  if lane == 0 then s.issued.getLsbD 0
  else if lane == 1 then s.issued.getLsbD 1
  else if lane == 2 then s.issued.getLsbD 2
  else s.issued.getLsbD 3

def issue (s : Image) (lane : BitVec 2) : Image :=
  { s with issued := s.issued |||
      (if lane == 0 then 1 else if lane == 1 then 2 else if lane == 2 then 4 else 8) }

def workValid (coupled : Bool) (s : Image) : Bool :=
  !(coupled && s.x && s.y)

def ownValid (exclusive : Bool) (s : Image) : Bool :=
  let leftOccupied := s.r0 != 0 || s.r1 != 0 || s.r2 != 0
  let parentMask := if s.parent == 1 then s.r0 else if s.parent == 2 then s.r1 else s.r2
  !(s.r0 != 0 && (s.r1 != 0 || s.r2 != 0)) &&
  !(s.r1 != 0 && s.r2 != 0) &&
  !(exclusive && s.r3 != 0 && leftOccupied) &&
  (s.r0 == 0 || s.issued.getLsbD 0) &&
  (s.r1 == 0 || s.issued.getLsbD 1) &&
  (s.r2 == 0 || s.issued.getLsbD 2) &&
  (s.r3 == 0 || s.issued.getLsbD 3) &&
  (s.parent == 0 || (s.r3 != 0 && (s.r3 &&& ~~~parentMask) == 0))

def legal (coupled exclusive : Bool) (s : Image) : Bool :=
  if s.established then workValid coupled s && ownValid exclusive s
  else !s.x && !s.y && !s.content && s.issued == 0 &&
    s.r0 == 0 && s.r1 == 0 && s.r2 == 0 && s.r3 == 0 && s.parent == 0

def unused (s : Image) (lane : BitVec 2) : Bool := !issued s lane

def grant (s : Image) (lane : BitVec 2) (value : BitVec 3) : Image :=
  let updated := issue (writeRights s lane value) lane
  if lane == 3 then { updated with parent := 0 } else updated

def restrict (s : Image) (lane : BitVec 2) (value : BitVec 3) : Image :=
  let updated := writeRights s lane value
  if lane == 3 then
    if value == 0 then { updated with parent := 0 } else updated
  else if s.parent == lane + 1 then
    let child := s.r3 &&& value
    { updated with r3 := child, parent := if child == 0 then 0 else s.parent }
  else updated

def replaceLane (s : Image) (old new : BitVec 2) : Image :=
  issue (writeRights (restrict s old 0) new (rights s old)) new

def delegate (s : Image) (lane : BitVec 2) (value : BitVec 3) : Image :=
  { issue s 3 with r3 := value, parent := lane + 1 }

def vacantForGrant (s : Image) (exclusive : Bool) (lane : BitVec 2) : Bool :=
  let leftFree := s.r0 == 0 && s.r1 == 0 && s.r2 == 0
  if lane == 3 then !exclusive || leftFree
  else leftFree && (!exclusive || s.r3 == 0)

theorem unusedImpliesNoRights (s : Image) (c e : Bool) (lane : BitVec 2)
    (before : legal c e s = true) (unusedLane : unused s lane = true) :
    rights s lane = 0 := by
  cases s
  simp only [legal, workValid, ownValid, unused, issued, rights] at *
  bv_decide

theorem establishmentPreserves (s : Image) (c e : Bool)
    (before : legal c e s = true) (absent : s.established = false) :
    legal c e { s with established := true, content := false } = true := by
  cases s
  simp only [legal, workValid, ownValid] at *
  bv_decide

theorem grantResidual (s : Image) (c e : Bool) (lane : BitVec 2) (value : BitVec 3)
    (before : legal c e s = true) (present : s.established = true)
    (fresh : unused s lane = true) (positive : value ≠ 0) :
    legal c e (grant s lane value) = vacantForGrant s e lane := by
  cases s
  simp only [legal, workValid, ownValid, unused, issued, grant, issue, writeRights, vacantForGrant] at *
  bv_decide

theorem restrictPreserves (s : Image) (c e : Bool) (lane : BitVec 2) (value : BitVec 3)
    (before : legal c e s = true) (present : s.established = true)
    (active : rights s lane ≠ 0) (attenuate : value &&& ~~~(rights s lane) = 0) :
    legal c e (restrict s lane value) = true := by
  cases s
  simp only [legal, workValid, ownValid, rights, restrict, writeRights] at *
  bv_decide

theorem replacePreserves (s : Image) (c e : Bool) (old new : BitVec 2)
    (before : legal c e s = true) (present : s.established = true)
    (oldLeft : old ≠ 3) (newLeft : new ≠ 3)
    (active : rights s old ≠ 0) (fresh : unused s new = true) :
    legal c e (replaceLane s old new) = true := by
  cases s
  simp only [legal, workValid, ownValid, rights, unused, issued, replaceLane, restrict,
    issue, writeRights] at *
  bv_decide

theorem delegateResidual (s : Image) (c e : Bool) (lane : BitVec 2) (value : BitVec 3)
    (before : legal c e s = true) (present : s.established = true)
    (parentLane : lane ≠ 3) (fresh : unused s 3 = true) (positive : value ≠ 0)
    (contained : value &&& ~~~(rights s lane) = 0) :
    legal c e (delegate s lane value) = !e := by
  cases s
  simp only [legal, workValid, ownValid, rights, unused, issued, delegate, issue] at *
  bv_decide

theorem pairResidual (s : Image) (c e left right : Bool)
    (before : legal c e s = true) (present : s.established = true) :
    legal c e { s with x := left, y := right } = !(c && left && right) := by
  cases s
  simp only [legal, workValid, ownValid] at *
  bv_decide

theorem contentPreserves (s : Image) (c e content : Bool)
    (before : legal c e s = true) (present : s.established = true) :
    legal c e { s with content } = true := by
  cases s
  simp only [legal, workValid, ownValid] at *
  bv_decide

#print axioms unusedImpliesNoRights
#print axioms establishmentPreserves
#print axioms grantResidual
#print axioms restrictPreserves
#print axioms replacePreserves
#print axioms delegateResidual
#print axioms pairResidual
#print axioms contentPreserves

end Kernel0.Substrate.InvariantSpecialization
