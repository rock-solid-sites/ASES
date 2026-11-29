import Std

namespace Kernel0.Substrate.IssuanceFrontier

def enabled {Lane : Type} (before : Lane → Lane → Prop) (spent : Lane → Prop) (lane : Lane) : Prop :=
  ¬ spent lane ∧ ∀ earlier, before earlier lane → spent earlier

theorem frontierReconstructs {Lane : Type}
    (before : Lane → Lane → Prop) (rank : Lane → Nat)
    (ranks : ∀ {earlier later}, before earlier later → rank earlier < rank later)
    (transitive : ∀ {a b c}, before a b → before b c → before a c)
    (spent : Lane → Prop)
    (closed : ∀ {earlier later}, before earlier later → spent later → spent earlier)
    (lane : Lane) :
    ¬ spent lane ↔ ∃ edge, enabled before spent edge ∧ (edge = lane ∨ before edge lane) := by
  classical
  have forward : ∀ number (current : Lane), rank current = number → ¬ spent current →
      ∃ edge, enabled before spent edge ∧ (edge = current ∨ before edge current) := by
    intro number
    induction number using Nat.strongRecOn with
    | ind number smaller =>
      intro current atRank unused
      by_cases ready : enabled before spent current
      · exact ⟨current, ready, Or.inl rfl⟩
      · have missing : ∃ earlier, before earlier current ∧ ¬ spent earlier := by
          apply Classical.byContradiction
          intro noMissing
          apply ready
          refine ⟨unused, ?_⟩
          intro earlier order
          apply Classical.byContradiction
          intro earlierUnused
          exact noMissing ⟨earlier, order, earlierUnused⟩
        obtain ⟨earlier, order, earlierUnused⟩ := missing
        have smallerRank : rank earlier < number := by rw [← atRank]; exact ranks order
        obtain ⟨edge, ready, reaches⟩ := smaller (rank earlier) smallerRank earlier rfl earlierUnused
        refine ⟨edge, ready, Or.inr ?_⟩
        rcases reaches with rfl | earlierOrder
        · exact order
        · exact transitive earlierOrder order
  constructor
  · exact forward (rank lane) lane rfl
  · rintro ⟨edge, ready, rfl | order⟩
    · exact ready.1
    · exact fun spentLane => ready.1 (closed order spentLane)

theorem sameGrantProbesImplySameSpending {Lane Representation : Type}
    (encode : (Lane → Bool) → Representation) (canGrant : Representation → Lane → Bool)
    (faithful : ∀ spent lane, canGrant (encode spent) lane = !spent lane)
    (first second : Lane → Bool) (same : encode first = encode second) :
    first = second := by
  funext lane
  have equalProbe := (faithful first lane).symm.trans
    ((congrArg (fun state => canGrant state lane) same).trans (faithful second lane))
  simpa using equalProbe

example : 2^4 = 16 ∧ 4 + 1 = 5 := by decide

#print axioms frontierReconstructs
#print axioms sameGrantProbesImplySameSpending

end Kernel0.Substrate.IssuanceFrontier
