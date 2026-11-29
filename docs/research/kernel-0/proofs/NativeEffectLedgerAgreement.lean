import Lean

/-! Equality of a complete acceptance map and an owner map of settled effects. -/

namespace Kernel0.NativeEffectLedgerAgreement

structure Receipt where
  payloadIdentity : Nat
  sequence : Nat
  deriving DecidableEq

inductive OwnerRow where
  | unresolved
  | published (receipt : Receipt)
  deriving DecidableEq

variable {Key : Type}

def NoUnresolved (owner : Key → Option OwnerRow) : Prop :=
  ∀ key, owner key ≠ some .unresolved

def WitnessCovered (owner : Key → Option OwnerRow)
    (witness : Key → Option Receipt) : Prop :=
  ∀ key receipt, witness key = some receipt → owner key = some (.published receipt)

def OwnerCovered (owner : Key → Option OwnerRow)
    (witness : Key → Option Receipt) : Prop :=
  ∀ key receipt, owner key = some (.published receipt) → witness key = some receipt

theorem clear_iff_same_published_ledger
    (owner : Key → Option OwnerRow) (witness : Key → Option Receipt) :
    NoUnresolved owner ∧ WitnessCovered owner witness ∧ OwnerCovered owner witness ↔
      ∀ key, owner key = (witness key).map OwnerRow.published := by
  constructor
  · rintro ⟨noUnresolved, witnessCovered, ownerCovered⟩ key
    cases entry : witness key with
    | some receipt => exact witnessCovered key receipt entry
    | none =>
        cases selected : owner key with
        | none => rfl
        | some row =>
            cases row with
            | unresolved => exact (noUnresolved key selected).elim
            | published receipt =>
                have supported := ownerCovered key receipt selected
                rw [entry] at supported
                contradiction
  · intro sameLedger
    refine ⟨?_, ?_, ?_⟩
    · intro key
      rw [sameLedger key]
      cases witness key <;> simp
    · intro key receipt witnessed
      simp [sameLedger key, witnessed]
    · intro key receipt ownerEntry
      rw [sameLedger key] at ownerEntry
      cases entry : witness key <;> simp_all

theorem a_missing_owner_entry_is_invisible_to_the_pending_test (receipt : Receipt) :
    NoUnresolved (fun _ : Unit => none) ∧
    OwnerCovered (fun _ : Unit => none) (fun _ => some receipt) ∧
    ¬ WitnessCovered (fun _ : Unit => none) (fun _ => some receipt) := by
  refine ⟨by simp [NoUnresolved], by simp [OwnerCovered], ?_⟩
  intro covered
  have missing := covered () receipt rfl
  contradiction

theorem a_missing_witness_entry_needs_the_other_direction (receipt : Receipt) :
    NoUnresolved (fun _ : Unit => some (.published receipt)) ∧
    WitnessCovered (fun _ : Unit => some (.published receipt)) (fun _ => none) ∧
    ¬ OwnerCovered (fun _ : Unit => some (.published receipt)) (fun _ => none) := by
  refine ⟨by simp [NoUnresolved], by simp [WitnessCovered], ?_⟩
  intro covered
  have missing := covered () receipt rfl
  contradiction

#print axioms clear_iff_same_published_ledger
#print axioms a_missing_owner_entry_is_invisible_to_the_pending_test
#print axioms a_missing_witness_entry_needs_the_other_direction

end Kernel0.NativeEffectLedgerAgreement
