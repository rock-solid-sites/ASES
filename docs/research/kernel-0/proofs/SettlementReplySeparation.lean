import Lean

/-! A source-shaped model of two reply and settlement contracts. -/

namespace Kernel0.SettlementReplySeparation

inductive SinkReply where
  | accepted | historical | conflict | unresolved
  deriving DecidableEq

inductive OwnerStatus where
  | pending | published
  deriving DecidableEq

def replaySeen (payloadMatches oldPublicationVerified : Bool) : SinkReply :=
  if !payloadMatches then .conflict
  else if oldPublicationVerified then .historical else .unresolved

def backgroundSettlement (verified : Bool) (status : OwnerStatus) : OwnerStatus :=
  if verified then .published else status

def replyGatedSettlement (reply : SinkReply) (verified : Bool)
    (status : OwnerStatus) : OwnerStatus :=
  match reply with
  | .accepted | .historical => backgroundSettlement verified status
  | .conflict | .unresolved => status

theorem conflict_can_coincide_with_existing_owner_repair :
    replaySeen false true = .conflict ∧
    backgroundSettlement true .pending = .published :=
  ⟨rfl, rfl⟩

theorem stronger_conflict_frame_holds_under_reply_gate
    (proofVerified : Bool) (status : OwnerStatus) :
    replyGatedSettlement .conflict proofVerified status = status := by
  simp [replyGatedSettlement]

theorem successful_replies_remain_eligible_for_settlement
    (reply : SinkReply) (valid : reply = .accepted ∨ reply = .historical)
    (proofVerified : Bool) (status : OwnerStatus) :
    replyGatedSettlement reply proofVerified status =
      backgroundSettlement proofVerified status := by
  rcases valid with rfl | rfl <;> rfl

#print axioms conflict_can_coincide_with_existing_owner_repair
#print axioms stronger_conflict_frame_holds_under_reply_gate
#print axioms successful_replies_remain_eligible_for_settlement

end Kernel0.SettlementReplySeparation
