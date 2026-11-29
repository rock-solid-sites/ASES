import Std

namespace Kernel0.Substrate.MonotoneEvaluation

variable {Field Bit Result : Type}

def addsFields (small large : Field → Option Bit) : Prop :=
  ∀ field value, small field = some value → large field = some value

def suitable (seen : Field → Option Bit) (actual : Field → Bit) : Prop :=
  ∀ field value, seen field = some value → actual field = value

def certificate (legal : (Field → Bit) → Prop) (compute : (Field → Bit) → Result)
    (seen : Field → Option Bit) (result : Result) : Prop :=
  (∃ actual, legal actual ∧ suitable seen actual) ∧
  ∀ actual, legal actual → suitable seen actual → compute actual = result

def asserted (legal : (Field → Bit) → Prop) (compute : (Field → Bit) → Result)
    (seen : Field → Option Bit) (result : Result) : Prop :=
  ∃ term, addsFields term seen ∧ certificate legal compute term result

theorem persists {legal : (Field → Bit) → Prop} {compute : (Field → Bit) → Result}
    {before after : Field → Option Bit} {result : Result}
    (more : addsFields before after) (claimed : asserted legal compute before result) :
    asserted legal compute after result := by
  obtain ⟨term, visible, valid⟩ := claimed
  exact ⟨term, fun field value h => more field value (visible field value h), valid⟩

theorem soundForActual {legal : (Field → Bit) → Prop} {compute : (Field → Bit) → Result}
    {seen : Field → Option Bit} {actual : Field → Bit} {result : Result}
    (wellformed : legal actual) (coherent : suitable seen actual)
    (claimed : asserted legal compute seen result) : compute actual = result := by
  obtain ⟨_, visible, _, correct⟩ := claimed
  exact correct actual wellformed (fun field value h => coherent field value (visible field value h))

theorem earliestCertificate {legal : (Field → Bit) → Prop} {compute : (Field → Bit) → Result}
    {seen : Field → Option Bit} {result : Result}
    (existsActual : ∃ actual, legal actual ∧ suitable seen actual) :
    asserted legal compute seen result ↔
      ∀ actual, legal actual → suitable seen actual → compute actual = result := by
  constructor
  · intro claim actual lawful coherent
    exact soundForActual lawful coherent claim
  · intro correct
    exact ⟨seen, fun _ _ h => h, existsActual, correct⟩

theorem fullInputGivesResult {legal : (Field → Bit) → Prop}
    (compute : (Field → Bit) → Result) (actual : Field → Bit) (wellformed : legal actual) :
    asserted legal compute (fun field => some (actual field)) (compute actual) := by
  apply (earliestCertificate ⟨actual, wellformed, fun _ _ h => Option.some.inj h⟩).mpr
  intro other _ coherent
  apply congrArg compute
  funext field
  exact coherent field (actual field) rfl

def outputZero (zeroX zeroY : Bool) : Bool := zeroX && zeroY

-- A cleared output cannot attest that every old internal input has cleared.
example : outputZero true false = false ∧ outputZero true true = true := by decide

#print axioms persists
#print axioms soundForActual
#print axioms earliestCertificate
#print axioms fullInputGivesResult

end Kernel0.Substrate.MonotoneEvaluation
