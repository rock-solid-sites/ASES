import Lean

/-! Publication membership can survive a suffix that changes current authority. -/

namespace Kernel0.SettlementBelowJournalTail

inductive Event where
  | effect (request : Nat)
  | replace
  deriving DecidableEq

def applyVersion (version : Nat) (event : Event) : Nat :=
  match event with
  | .effect _ => version
  | .replace => version + 1

structure Cut where
  journal : List Event
  version : Nat
  deriving DecidableEq

def replayCut (initialVersion : Nat) (journal : List Event) : Cut :=
  ⟨journal, journal.foldl applyVersion initialVersion⟩

theorem published_membership_survives_local_suffix
    (published suffix : List Event) (request : Nat)
    (included : .effect request ∈ published) :
    .effect request ∈ published ++ suffix :=
  List.mem_append_left suffix included

theorem control_can_move_a_unique_published_effect_below_the_tail (request : Nat) :
    .effect request ∈ ([.effect request] : List Event) ∧
    ([.effect request, .replace] : List Event).getLast? ≠ some (.effect request) ∧
    ([.effect request, .replace] : List Event).count (.effect request) = 1 := by
  simp

theorem the_authority_vector_of_a_prefix_needs_its_own_replay
    (initialVersion request : Nat) :
    let published := [Event.effect request]
    let fullCut := replayCut initialVersion (published ++ [Event.replace])
    { fullCut with journal := published } ≠ replayCut initialVersion published := by
  dsimp only
  intro equality
  have sameVersion := congrArg Cut.version equality
  change initialVersion + 1 = initialVersion at sameVersion
  exact Nat.succ_ne_self initialVersion sameVersion

#print axioms published_membership_survives_local_suffix
#print axioms control_can_move_a_unique_published_effect_below_the_tail
#print axioms the_authority_vector_of_a_prefix_needs_its_own_replay

end Kernel0.SettlementBelowJournalTail
