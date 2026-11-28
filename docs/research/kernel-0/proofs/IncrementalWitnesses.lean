import Lean

/-! Each retained candidate must inherit a genuine abstract history. -/

namespace Kernel0.IncrementalWitnesses

inductive Path {State Event : Type} (initial : State → Prop)
    (step : State → Event → State → Prop) : State → List Event → Prop where
  | start {state} : initial state → Path initial step state []
  | advance {before after event past} :
    Path initial step before past → step before event after →
    Path initial step after (event :: past)

theorem retained_candidates_have_a_prefix_witness
    {Verifier Candidate Event : Type}
    (startVerifier : Verifier → Prop) (startCandidate : Candidate → Prop)
    (transition : Verifier → Event → Verifier → Prop)
    (abstractStep : Candidate → Event → Candidate → Prop)
    (retains : Verifier → Candidate → Prop)
    (base : ∀ {verifier candidate}, startVerifier verifier → retains verifier candidate →
      startCandidate candidate)
    (parent : ∀ {before after event candidate}, transition before event after →
      retains after candidate → ∃ prior, retains before prior ∧ abstractStep prior event candidate)
    {verifier : Verifier} {events : List Event}
    (history : Path startVerifier transition verifier events) :
    ∀ candidate, retains verifier candidate → Path startCandidate abstractStep candidate events := by
  induction history with
  | start initial =>
    exact fun _ kept => Path.start (base initial kept)
  | advance _ next earlier =>
    intro candidate kept
    obtain ⟨prior, wasKept, advances⟩ := parent next kept
    exact Path.advance (earlier prior wasKept) advances

theorem each_possible_revelation_forces_a_candidate
    {Signal Profile : Type} (possible : Signal → Profile → Prop)
    (retained : Signal → Profile → Prop)
    (answer : Profile → Profile → Prop)
    (exact : ∀ {witness actual}, answer witness actual → witness = actual)
    (complete : ∀ {signal actual}, possible signal actual →
      ∃ witness, retained signal witness ∧ answer witness actual)
    {signal : Signal} {actual : Profile} (canReveal : possible signal actual) :
    retained signal actual := by
  obtain ⟨witness, included, sound⟩ := complete canReveal
  exact exact sound ▸ included

#print axioms retained_candidates_have_a_prefix_witness
#print axioms each_possible_revelation_forces_a_candidate

end Kernel0.IncrementalWitnesses
