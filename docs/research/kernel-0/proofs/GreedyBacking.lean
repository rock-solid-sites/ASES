import Lean

/-! Exact blocking condition for materializing indivisible unit reservations. -/

namespace Kernel0.GreedyBacking

structure Valid {Request Slot : Type} (allowed held : Request → Slot → Prop) : Prop where
  typed : ∀ {request slot}, held request slot → allowed request slot
  oneSlot : ∀ {request first second}, held request first → held request second → first = second
  oneHolder : ∀ {first second slot}, held first slot → held second slot → first = second

def Free {Request Slot : Type} (held : Request → Slot → Prop) (slot : Slot) : Prop :=
  ∀ request, ¬ held request slot

def Unbound {Request Slot : Type} (held : Request → Slot → Prop) (request : Request) : Prop :=
  ∀ slot, ¬ held request slot

def CoversNeighbours {Request Slot : Type} (allowed held : Request → Slot → Prop)
    (request : Request) : Prop :=
  ∀ slot, allowed request slot → ∃ other, other ≠ request ∧ held other slot

theorem greedy_dead_end_iff_some_partial_assignment_covers_neighbours
    {Request Slot : Type} (allowed : Request → Slot → Prop) (request : Request) :
    (∃ held, Valid allowed held ∧ Unbound held request ∧
      ¬ ∃ slot, allowed request slot ∧ Free held slot) ↔
    (∃ held, Valid allowed held ∧ CoversNeighbours allowed held request) := by
  classical
  constructor
  · rintro ⟨held, valid, unbound, stuck⟩
    refine ⟨held, valid, ?_⟩
    intro slot canUse
    have heldBySomeone : ∃ other, held other slot := by
      by_cases claimed : ∃ other, held other slot
      · exact claimed
      · exact False.elim (stuck ⟨slot, canUse, fun other uses =>
          claimed ⟨other, uses⟩⟩)
    obtain ⟨other, claimed⟩ := heldBySomeone
    exact ⟨other, fun same => unbound slot (same ▸ claimed), claimed⟩
  · rintro ⟨held, valid, covers⟩
    let trimmed := fun other slot => other ≠ request ∧ held other slot
    refine ⟨trimmed, ⟨fun uses => valid.typed uses.2,
      fun first second => valid.oneSlot first.2 second.2,
      fun first second => valid.oneHolder first.2 second.2⟩, ?_, ?_⟩
    · exact fun _ uses => uses.1 rfl
    · rintro ⟨slot, canUse, free⟩
      obtain ⟨other, different, uses⟩ := covers slot canUse
      exact free other ⟨different, uses⟩

def supports (firstRequest firstSlot : Bool) : Prop :=
  firstRequest = true ∨ firstSlot = true

def full (request slot : Bool) : Prop :=
  request = !slot

def unfortunate (request slot : Bool) : Prop :=
  request = true ∧ slot = true

theorem globally_feasible_and_locally_blockable :
    (Valid supports full ∧ ∀ request, ∃ slot, full request slot) ∧
      (Valid supports unfortunate ∧ CoversNeighbours supports unfortunate false) := by
  constructor
  · constructor
    · constructor
      · intro request slot uses
        cases request <;> cases slot <;> simp_all [full, supports]
      · intro request first second hf hs
        cases first <;> cases second <;> simp_all [full]
      · intro first second slot hf hs
        exact hf.trans hs.symm
    · intro request
      exact ⟨!request, by cases request <;> rfl⟩
  · constructor
    · exact ⟨fun uses => Or.inl uses.1,
        fun first second => first.2.trans second.2.symm,
        fun first second => first.1.trans second.1.symm⟩
    · intro slot canUse
      refine ⟨true, by decide, rfl, ?_⟩
      simpa [supports] using canUse

#print axioms greedy_dead_end_iff_some_partial_assignment_covers_neighbours
#print axioms globally_feasible_and_locally_blockable

end Kernel0.GreedyBacking
