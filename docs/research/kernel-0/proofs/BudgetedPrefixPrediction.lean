import Lean

/-! Discrete mass accounting for predictions made before a later revelation. -/

namespace Kernel0.BudgetedPrefixPrediction

theorem sum_of_bounded_masses (masses : List Nat) (limit : Nat)
    (each : ∀ mass, mass ∈ masses → mass ≤ limit) :
    masses.sum ≤ masses.length * limit := by
  induction masses with
  | nil => simp
  | cons mass rest ih =>
    have current := each mass (List.mem_cons_self ..)
    have remaining := ih (fun next contained =>
      each next (List.mem_cons_of_mem _ contained))
    simp only [List.sum_cons, List.length_cons, Nat.succ_mul]
    omega

theorem retained_prediction_mass_bound (signals : List (List Nat))
    (width perProfile : Nat)
    (limited : ∀ selected, selected ∈ signals → selected.length ≤ width)
    (marginal : ∀ selected, selected ∈ signals →
      ∀ mass, mass ∈ selected → mass ≤ perProfile) :
    (signals.map List.sum).sum ≤ signals.length * (width * perProfile) := by
  have bound := sum_of_bounded_masses (signals.map List.sum) (width * perProfile)
  simpa only [List.length_map] using bound (by
    intro aggregate appears
    obtain ⟨kept, member, rfl⟩ := List.mem_map.mp appears
    exact Nat.le_trans (sum_of_bounded_masses kept perProfile (marginal kept member))
      (Nat.mul_le_mul_right _ (limited kept member)))

#print axioms sum_of_bounded_masses
#print axioms retained_prediction_mass_bound

end Kernel0.BudgetedPrefixPrediction
