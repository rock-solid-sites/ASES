import Lean

/-! Robust and world-specific overlap of half-open lease intervals. -/

namespace Kernel0.JointLeaseWindow

def live {Issuer World : Type} (offset : World → Issuer → Int)
    (starts ends : Issuer → Int) (time : Int) (world : World) : Prop :=
  ∀ issuer, starts issuer ≤ time + offset world issuer ∧
    time + offset world issuer < ends issuer

theorem exact_uniform_timestamp {Issuer World : Type}
    (offset : World → Issuer → Int) (starts ends lower upper : Issuer → Int)
    (bound : ∀ world issuer, lower issuer ≤ offset world issuer ∧
      offset world issuer ≤ upper issuer)
    (attainLower : ∀ issuer, ∃ world, offset world issuer = lower issuer)
    (attainUpper : ∀ issuer, ∃ world, offset world issuer = upper issuer)
    (time : Int) :
    (∀ world, live offset starts ends time world) ↔
    ∀ issuer, starts issuer - lower issuer ≤ time ∧ time < ends issuer - upper issuer := by
  constructor
  · intro uniform issuer
    obtain ⟨lowWorld, low⟩ := attainLower issuer
    obtain ⟨highWorld, high⟩ := attainUpper issuer
    have first := (uniform lowWorld issuer).1
    have last := (uniform highWorld issuer).2
    omega
  · intro safe world issuer
    obtain ⟨first, last⟩ := safe issuer
    obtain ⟨above, below⟩ := bound world issuer
    constructor <;> omega

theorem overlap_iff_every_start_precedes_every_end {Issuer : Type}
    (starts ends : Issuer → Int) (latest : Issuer)
    (dominates : ∀ issuer, starts issuer ≤ starts latest) :
    (∃ time, ∀ issuer, starts issuer ≤ time ∧ time < ends issuer) ↔
    ∀ first last, starts first < ends last := by
  constructor
  · rintro ⟨time, inside⟩ first last
    exact Int.lt_of_le_of_lt (inside first).1 (inside last).2
  · intro anyPair
    exact ⟨starts latest, fun issuer => ⟨dominates issuer, anyPair latest issuer⟩⟩

def sharedOffset (world : Bool) (_ : Bool) : Int :=
  if world then 2 else -2

theorem overlap_without_a_uniform_timestamp :
    (∀ world, ∃ time, live sharedOffset (fun _ => 0) (fun _ => 1) time world) ∧
    ¬ ∃ time, ∀ world, live sharedOffset (fun _ => 0) (fun _ => 1) time world := by
  constructor
  · intro world
    refine ⟨-(sharedOffset world false), ?_⟩
    intro issuer
    change 0 ≤ -(sharedOffset world false) + sharedOffset world issuer ∧
      -(sharedOffset world false) + sharedOffset world issuer < 1
    cases world <;> simp [sharedOffset]
  · rintro ⟨time, uniform⟩
    have positive := (uniform true false).2
    have negative := (uniform false false).1
    simp [sharedOffset] at positive negative
    omega

#print axioms exact_uniform_timestamp
#print axioms overlap_iff_every_start_precedes_every_end
#print axioms overlap_without_a_uniform_timestamp

end Kernel0.JointLeaseWindow
