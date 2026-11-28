import Lean

/-! Scope unions under deletion-only changes to role links. -/

namespace Kernel0.SelectiveRoleWithdrawals

def Subset {Atom : Type} (first second : Atom → Prop) : Prop :=
  ∀ item, first item → second item

def Allows {Role Target : Type} (enabled : Role → Prop)
    (scope : Role → Target → Prop) (target : Target) : Prop :=
  ∃ role, enabled role ∧ scope role target

theorem one_target_withdrawal_iff_separation {Role Target : Type}
    (enabled : Role → Prop) (scope : Role → Target → Prop) (remove : Target) :
    (∃ kept, Subset kept enabled ∧ ¬ Allows kept scope remove ∧
      ∀ other, other ≠ remove → Allows kept scope other) ↔
    (∀ other, other ≠ remove →
      ∃ role, enabled role ∧ scope role other ∧ ¬ scope role remove) := by
  constructor
  · rintro ⟨kept, allowed, excluded, remainder⟩ other different
    obtain ⟨role, stillKept, covers⟩ := remainder other different
    exact ⟨role, allowed role stillKept, covers,
      fun hasRemoved => excluded ⟨role, stillKept, hasRemoved⟩⟩
  · intro eachOther
    refine ⟨fun role => enabled role ∧ ¬ scope role remove,
      fun _ active => active.1, ?_, ?_⟩
    · rintro ⟨_, ⟨_, excludes⟩, covers⟩
      exact excludes covers
    · intro other different
      obtain ⟨role, active, covers, excludes⟩ := eachOther other different
      exact ⟨role, ⟨active, excludes⟩, covers⟩

theorem all_remainders_iff_singleton_roles {Role Target : Type}
    (enabled : Role → Prop) (scope : Role → Target → Prop) :
    (∀ wanted : Target → Prop, ∃ kept, Subset kept enabled ∧
      ∀ target, Allows kept scope target ↔ wanted target) ↔
    ∀ target, ∃ role, enabled role ∧ scope role target ∧
      ∀ other, scope role other → other = target := by
  constructor
  · intro all target
    obtain ⟨kept, allowed, exact⟩ := all (fun other => other = target)
    obtain ⟨role, active, covers⟩ := (exact target).mpr rfl
    exact ⟨role, allowed role active, covers,
      fun other included => (exact other).mp ⟨role, active, included⟩⟩
  · intro singleton wanted
    refine ⟨fun role => enabled role ∧ ∀ target, scope role target → wanted target,
      fun _ active => active.1, ?_⟩
    intro target
    constructor
    · rintro ⟨role, ⟨_, bounded⟩, covers⟩
      exact bounded target covers
    · intro required
      obtain ⟨role, active, covers, only⟩ := singleton target
      exact ⟨role, ⟨active, fun other held => (only other held).symm ▸ required⟩, covers⟩

#print axioms one_target_withdrawal_iff_separation
#print axioms all_remainders_iff_singleton_roles

end Kernel0.SelectiveRoleWithdrawals
