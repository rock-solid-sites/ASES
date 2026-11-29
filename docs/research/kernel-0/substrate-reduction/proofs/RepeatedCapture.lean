import Std

namespace Kernel0.Substrate.RepeatedCapture

structure Pulse where
  rises : Nat
  falls : Nat

def highAt (pulse : Pulse) (cut : Nat) : Prop :=
  pulse.rises ≤ cut ∧ cut < pulse.falls

theorem heldThroughCapture (pulse : Pulse) (capture : Nat)
    (received : pulse.rises ≤ capture) (held : capture < pulse.falls) :
    highAt pulse capture :=
  ⟨received, held⟩

theorem resetSeparates {Rail : Type} (old next : Rail → Pulse) (cleared : Nat)
    (oldGone : ∀ rail, (old rail).falls ≤ cleared)
    (nextAfter : ∀ rail, cleared ≤ (next rail).rises)
    (i j : Rail) (cut : Nat) :
    ¬ (highAt (old i) cut ∧ highAt (next j) cut) := by
  rintro ⟨⟨_, oldHigh⟩, ⟨nextHigh, _⟩⟩
  exact Nat.not_lt_of_ge (Nat.le_trans (oldGone i) (Nat.le_trans (nextAfter j) nextHigh)) oldHigh

theorem canRecognizeOnlyDifferentObservations {Observation Output : Type}
    (decide : Observation → Output) (first second : Observation) (same : first = second) :
    decide first = decide second :=
  congrArg decide same

def oldA : Pulse := ⟨1, 8⟩
def oldB : Pulse := ⟨2, 5⟩
def newB : Pulse := ⟨9, 12⟩
def newC : Pulse := ⟨6, 12⟩

-- Both phases obey per-wire order. At cut 7 an old A and new C make a third symbol.
example : highAt oldA 7 ∧ ¬ highAt oldB 7 ∧ ¬ highAt newB 7 ∧ highAt newC 7 := by
  simp [highAt, oldA, oldB, newB, newC]

#print axioms resetSeparates
#print axioms canRecognizeOnlyDifferentObservations

end Kernel0.Substrate.RepeatedCapture
