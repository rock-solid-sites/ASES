import Lean

/-! Source-shaped retry, pending and terminal predicates for a closed attempt. -/

namespace Kernel0.NativeRetirementContract

inductive Outcome where
  | reserved | localEvent | published | cancelled
  deriving DecidableEq

def currentPending (record : Outcome) : Bool :=
  record != .published

def unresolved (record : Outcome) : Bool :=
  match record with
  | .reserved | .localEvent => true
  | .published | .cancelled => false

def mayReserve (record : Option Outcome) (domainPending : Bool) : Bool :=
  record.isNone && !domainPending

theorem terminal_marker_alone_does_not_clear_current_pending_check :
    currentPending .cancelled = true ∧ unresolved .cancelled = false :=
  ⟨rfl, rfl⟩

theorem erasure_and_retained_marker_have_distinct_replay_behavior :
    mayReserve none false = true ∧ mayReserve (some .cancelled) false = false :=
  ⟨rfl, rfl⟩

theorem retirement_preserves_the_old_key_and_releases_pending :
    mayReserve (some .cancelled) (unresolved .cancelled) = false ∧
      mayReserve none (unresolved .cancelled) = true :=
  ⟨rfl, rfl⟩

theorem exact_negative_after_complete_cut {Key Epoch : Type}
    {accepts occurredAfter : Epoch → Key → Prop} {journal : Key → Prop}
    (epoch : Epoch) (key : Key)
    (pastComplete : accepts epoch key → journal key)
    (noEvent : ¬ journal key) (closed : ¬ occurredAfter epoch key) :
    ¬ (accepts epoch key ∨ occurredAfter epoch key) := by
  rintro (prior | later)
  · exact noEvent (pastComplete prior)
  · exact closed later

#print axioms terminal_marker_alone_does_not_clear_current_pending_check
#print axioms erasure_and_retained_marker_have_distinct_replay_behavior
#print axioms retirement_preserves_the_old_key_and_releases_pending
#print axioms exact_negative_after_complete_cut

end Kernel0.NativeRetirementContract
