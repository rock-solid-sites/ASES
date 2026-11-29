import Std

namespace Kernel0.Substrate.FaultyObservation

def compatible {Channel : Type} {Value : Channel → Type}
    (trueValues observed : (i : Channel) → Value i) (fault : Channel → Prop) : Prop :=
  ∀ i, ¬ fault i → observed i = trueValues i

theorem overlapExactly {Channel : Type} {Value : Channel → Type}
    (a b : (i : Channel) → Value i) (faultA faultB : Channel → Prop) :
    (∃ obs, compatible a obs faultA ∧ compatible b obs faultB) ↔
      (∀ i, ¬ faultA i → ¬ faultB i → a i = b i) := by
  classical
  constructor
  · rintro ⟨obs, matchesA, matchesB⟩ i healthyA healthyB
    exact (matchesA i healthyA).symm.trans (matchesB i healthyB)
  · intro agree
    let obs := fun i => if faultA i then b i else a i
    refine ⟨obs, ?_, ?_⟩
    · intro i healthy
      simp [obs, healthy]
    · intro i healthy
      by_cases bad : faultA i
      · simp [obs, bad]
      · simp [obs, bad, agree i bad healthy]

theorem verifiedEffectPossible {Observation : Type}
    (needsEffect forbiddenEffect : Observation → Prop) :
    (∃ effect : Observation → Prop,
      (∀ o, needsEffect o → effect o) ∧ (∀ o, forbiddenEffect o → ¬ effect o)) ↔
      (∀ o, ¬ (needsEffect o ∧ forbiddenEffect o)) := by
  constructor
  · rintro ⟨effect, positive, negative⟩ o ⟨yes, no⟩
    exact negative o no (positive o yes)
  · intro separated
    exact ⟨needsEffect, fun _ h => h, fun o no yes => separated o ⟨yes, no⟩⟩

theorem healthyOnlyThreshold (n f : Nat) :
    (∃ threshold : Nat, f < threshold ∧ threshold ≤ n) ↔ f < n := by
  constructor
  · rintro ⟨threshold, enough, possible⟩
    omega
  · intro enough
    exact ⟨f + 1, by omega, by omega⟩

theorem liveUnderFaultsThreshold (n f : Nat) :
    (∃ threshold : Nat, f < threshold ∧ threshold ≤ n - f) ↔ 2 * f < n := by
  constructor
  · rintro ⟨threshold, enough, possible⟩
    omega
  · intro enough
    exact ⟨f + 1, by omega, by omega⟩

#print axioms overlapExactly
#print axioms verifiedEffectPossible
#print axioms healthyOnlyThreshold
#print axioms liveUnderFaultsThreshold

end Kernel0.Substrate.FaultyObservation
