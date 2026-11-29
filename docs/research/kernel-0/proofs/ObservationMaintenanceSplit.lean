import Lean

/-! The authority and availability consequences of an observation/repair split. -/

namespace Kernel0.ObservationMaintenanceSplit

inductive Operation where
  | observe | maintain
  deriving DecidableEq

structure State where
  pending : Bool
  writerLive : Bool
  evidenceVerified : Bool

def next (operation : Operation) (authorized : Bool) (state : State) : State :=
  match operation with
  | .observe => state
  | .maintain =>
    if authorized && state.evidenceVerified then { state with pending := false } else state

def offlineRepair (authorized : Bool) (state : State) : State :=
  if state.writerLive then state else next .maintain authorized state

theorem every_observation_preserves_selected_state (authorized : Bool) (state : State) :
    next .observe authorized state = state := rfl

theorem separate_repair_requires_both_authority_and_evidence (authorized : Bool)
    (state : State) (pending : state.pending = true) :
    (next .maintain authorized state).pending = false ↔
      authorized = true ∧ state.evidenceVerified = true := by
  unfold next
  cases authorized <;> cases proof : state.evidenceVerified <;> simp_all

theorem offline_repair_waits_for_the_live_writer (authorized : Bool)
    (state : State) (live : state.writerLive = true) :
    offlineRepair authorized state = state := by
  simp [offlineRepair, live]

theorem live_authorized_maintenance_is_strictly_more_available :
    ∃ source : State, (offlineRepair true source).pending = true ∧
      (next .maintain true source).pending = false := by
  exact ⟨⟨true, true, true⟩, rfl, rfl⟩

#print axioms every_observation_preserves_selected_state
#print axioms separate_repair_requires_both_authority_and_evidence
#print axioms offline_repair_waits_for_the_live_writer
#print axioms live_authorized_maintenance_is_strictly_more_available

end Kernel0.ObservationMaintenanceSplit
