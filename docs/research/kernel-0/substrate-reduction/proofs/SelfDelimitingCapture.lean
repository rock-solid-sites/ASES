import Std

namespace Kernel0.Substrate.SelfDelimitingCapture

def contained {Rail : Type} (seen sent : Rail → Prop) : Prop :=
  ∀ rail, seen rail → sent rail

theorem canDecodeExactly {Message Rail : Type} (encode : Message → Rail → Prop) :
    (∃ decode : (Rail → Prop) → Option Message,
      (∀ m, decode (encode m) = some m) ∧
      (∀ m seen result, contained seen (encode m) → decode seen = some result → result = m))
    ↔ (∀ a b, contained (encode a) (encode b) → a = b) := by
  classical
  constructor
  · rintro ⟨decode, complete, sound⟩ a b inclusion
    exact sound b (encode a) a inclusion (complete a)
  · intro incomparable
    let decode : (Rail → Prop) → Option Message := fun seen =>
      if valid : ∃ m, encode m = seen then some (Classical.choose valid) else none
    refine ⟨decode, ?_, ?_⟩
    · intro m
      unfold decode
      split
      · rename_i valid
        apply congrArg some
        apply incomparable
        rw [Classical.choose_spec valid]
        exact fun _ h => h
      · rename_i absent
        exact False.elim (absent ⟨m, rfl⟩)
    · intro m seen result inclusion found
      unfold decode at found
      split at found
      · rename_i valid
        rw [← Option.some.inj found]
        apply incomparable
        rw [Classical.choose_spec valid]
        exact inclusion
      · contradiction

theorem incompleteCannotAppearComplete {Message Rail : Type} (encode : Message → Rail → Prop)
    (denyNoLater : (Rail → Prop) → Bool)
    (acceptsAll : ∀ m, denyNoLater (encode m) = false)
    (m : Message) (invalid : Rail → Prop)
    (inclusion : contained (encode m) invalid)
    (mustRejectAllPrefixes : ∀ seen, contained seen invalid → denyNoLater seen = true) :
    False := by
  have impossible := mustRejectAllPrefixes (encode m) inclusion
  rw [acceptsAll m] at impossible
  contradiction

def choose : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, k + 1 => choose n k + choose n (k + 1)

def capacity (n : Nat) : Nat := choose n (n / 2)

example : capacity 7 < 67 ∧ 67 ≤ capacity 8 := by decide
example : capacity 6 < 22 ∧ 22 ≤ capacity 7 := by decide
example : capacity 5 < 15 ∧ 15 ≤ capacity 6 := by decide
example : capacity 13 = 1716 ∧ capacity 14 = 3432 := by decide
example : 1 + 4 * 7 + 4 * 8 + 3 * 2 + 3 * 22 + 15 = 148 := by decide
example : 8 + 3 * 7 + 6 = 35 := by decide

#print axioms canDecodeExactly
#print axioms incompleteCannotAppearComplete

end Kernel0.Substrate.SelfDelimitingCapture
