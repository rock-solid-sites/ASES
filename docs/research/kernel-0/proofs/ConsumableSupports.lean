import Lean

/-! Static supports for effects that require consumable authority. -/

namespace Kernel0.ConsumableSupports

def permitted {Effect Token : Type} (supports : Effect → (Token → Prop) → Prop)
    (available : Token → Prop) (effect : Effect) : Prop :=
  ∃ support, supports effect support ∧ ∀ token, support token → available token

def joint {Effect Token : Type} (supports : Effect → (Token → Prop) → Prop)
    (available : Token → Prop) : Prop :=
  ∃ chooseSupport : Effect → Token → Prop,
    (∀ effect, supports effect (chooseSupport effect)) ∧
    (∀ effect token, chooseSupport effect token → available token) ∧
    (∀ {first second token}, chooseSupport first token → chooseSupport second token →
      first = second)

theorem joint_implies_each_is_permitted {Effect Token : Type}
    (supports : Effect → (Token → Prop) → Prop)
    (available : Token → Prop)
    (together : joint supports available) :
    ∀ effect, permitted supports available effect := by
  intro effect
  obtain ⟨chosen, valid, backed, _⟩ := together
  exact ⟨chosen effect, valid effect, backed effect⟩

theorem forced_common_token_refutes_joint {Effect Token : Type}
    (supports : Effect → (Token → Prop) → Prop)
    (available : Token → Prop)
    {first second : Effect} (distinct : first ≠ second) (token : Token)
    (forcedFirst : ∀ support, supports first support → support token)
    (forcedSecond : ∀ support, supports second support → support token) :
    ¬ joint supports available := by
  rintro ⟨chosen, valid, _, unique⟩
  exact distinct (unique (forcedFirst _ (valid first)) (forcedSecond _ (valid second)))

def bothNeedOne (_ : Bool) (support : Unit → Prop) : Prop :=
  support ()

theorem valid_separate_proofs_can_double_count_authority :
    (∀ effect, permitted bothNeedOne (fun _ => True) effect) ∧
    ¬ joint bothNeedOne (fun _ => True) := by
  constructor
  · intro _
    exact ⟨fun _ => True, trivial, fun _ _ => trivial⟩
  · exact forced_common_token_refutes_joint bothNeedOne _ (by decide : false ≠ true) ()
      (fun _ approved => approved) (fun _ approved => approved)

#print axioms joint_implies_each_is_permitted
#print axioms forced_common_token_refutes_joint
#print axioms valid_separate_proofs_can_double_count_authority

end Kernel0.ConsumableSupports
