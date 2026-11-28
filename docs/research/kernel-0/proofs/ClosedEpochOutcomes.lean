import Lean

/-! Recovering terminal attempt outcomes after closing a scoped epoch. -/

namespace Kernel0.ClosedEpochOutcomes

inductive Reply where
  | accepted | cancelled | unused
  deriving DecidableEq

def exactReply (accepted issued : Bool) : Reply :=
  if accepted then .accepted else if issued then .cancelled else .unused

def uniformReply (accepted : Bool) : Reply :=
  if accepted then .accepted else .cancelled

theorem exact_recovery_needs_negative_side_membership
    {Key State : Type} (encode : (Key → Bool) → State)
    (answer : State → Key → Reply)
    (accepted : Key → Bool)
    (reachable : (Key → Bool) → Prop)
    (correct : ∀ issued, reachable issued → ∀ key,
      answer (encode issued) key = exactReply (accepted key) (issued key))
    {first second : Key → Bool} (firstReachable : reachable first)
    (secondReachable : reachable second) (sameState : encode first = encode second)
    (key : Key) (eventless : accepted key = false) :
    first key = second key := by
  have firstReply := correct first firstReachable key
  have secondReply := correct second secondReachable key
  rw [sameState] at firstReply
  have sameReply := firstReply.symm.trans secondReply
  rw [eventless] at sameReply
  cases firstResult : first key <;> cases secondResult : second key <;>
    simp_all [exactReply]

theorem omit_issuance_when_retirement_is_uniform
    {Key : Type} (accepted : Key → Bool) (issued : Key → Bool) (key : Key) :
    (match exactReply (accepted key) (issued key) with
      | .accepted => Reply.accepted
      | .cancelled | .unused => Reply.cancelled) = uniformReply (accepted key) := by
  by_cases event : accepted key = true
  · simp [event, exactReply, uniformReply]
  · have noEvent : accepted key = false := Bool.eq_false_iff.mpr event
    rw [noEvent]
    cases issued key <;> rfl

inductive Disposition (Receipt : Type) where
  | pending | accepted (receipt : Receipt) | cancelled

inductive Decide {Receipt : Type} : Disposition Receipt → Disposition Receipt → Prop where
  | accept (receipt) : Decide .pending (.accepted receipt)
  | cancel : Decide .pending .cancelled
  | observe (record) : Decide record record

inductive Reach {Receipt : Type} : Disposition Receipt → Disposition Receipt → Prop where
  | self (record) : Reach record record
  | step {first middle last} : Decide first middle → Reach middle last → Reach first last

theorem terminal_stays_fixed {Receipt : Type} {first last : Disposition Receipt}
    (terminal : first ≠ .pending) (history : Reach first last) :
    last = first := by
  induction history with
  | self _ => rfl
  | step transition _ later =>
    cases transition with
    | accept _ => contradiction
    | cancel => contradiction
    | observe _ => exact later terminal

#print axioms exact_recovery_needs_negative_side_membership
#print axioms omit_issuance_when_retirement_is_uniform
#print axioms terminal_stays_fixed

end Kernel0.ClosedEpochOutcomes
