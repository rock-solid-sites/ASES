import Std

namespace Kernel0.Substrate.ContentBinding

theorem certificatesCannotRepairCollision {Content Code Witness : Type}
    (label : Content → Code) (equivalent : Content → Content → Prop)
    (verify : Code → Content → Witness → Prop)
    (complete : ∀ c, ∃ w, verify (label c) c w)
    (sound : ∀ c reported w, verify (label c) reported w → equivalent c reported)
    {a b : Content} (collision : label a = label b) : equivalent a b := by
  obtain ⟨w, goodForB⟩ := complete b
  exact sound a b w (collision.symm ▸ goodForB)

theorem staticLabelsExactlySeparate {Context Content Code : Type}
    (feasible : Context → Content → Prop) (label : Content → Code) :
    (∃ validate : Context → Code → Content → Prop,
      (∀ x c, feasible x c → validate x (label c) c) ∧
      (∀ x c candidate, feasible x c → validate x (label c) candidate → c = candidate)) ↔
    (∀ x a b, feasible x a → feasible x b → label a = label b → a = b) := by
  constructor
  · rintro ⟨validate, complete, sound⟩ x a b feasibleA feasibleB collision
    exact sound x a b feasibleA (collision.symm ▸ complete x b feasibleB)
  · intro separates
    let validate := fun x c candidate => feasible x candidate ∧ label candidate = c
    exact ⟨validate, fun _ _ possible => ⟨possible, rfl⟩,
      fun x c candidate possible h =>
        separates x c candidate possible h.1 h.2.symm⟩

example : ∀ a b c : Bool, a = b ∨ a = c ∨ b = c := by decide

#print axioms certificatesCannotRepairCollision
#print axioms staticLabelsExactlySeparate

end Kernel0.Substrate.ContentBinding
