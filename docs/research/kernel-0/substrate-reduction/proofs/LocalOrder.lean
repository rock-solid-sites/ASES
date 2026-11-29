import Std

namespace Kernel0.Substrate.LocalOrder

inductive Path {Event : Type} (step : Event → Event → Prop) : Event → Event → Nat → Prop
  | nil (event) : Path step event event 0
  | cons {start next finish length} :
      step start next → Path step next finish length → Path step start finish (length + 1)

theorem chordShortens {Event : Type} {step : Event → Event → Prop}
    {a b : Event} {forwardCount backCount : Nat}
    (forward : Path step a b forwardCount) (back : Path step b a backCount)
    (forwardLong : 2 ≤ forwardCount) (backLong : 2 ≤ backCount)
    (chord : step a b ∨ step b a) :
    ∃ event length, 0 < length ∧ length < forwardCount + backCount ∧
      Path step event event length := by
  rcases chord with ab | ba
  · exact ⟨a, backCount + 1, by omega, by omega, .cons ab back⟩
  · exact ⟨b, forwardCount + 1, by omega, by omega, .cons ba forward⟩

theorem commonOrderExcludesTriangle {Event : Type} {orient localOrder : Event → Event → Prop}
    {a b c : Event} (ab : orient a b) (bc : orient b c) (ca : orient c a)
    (orderAB : orient a b → localOrder a b) (orderBC : orient b c → localOrder b c)
    (orderCA : orient c a → localOrder c a)
    (trans : ∀ {x y z}, localOrder x y → localOrder y z → localOrder x z)
    (strict : ∀ x, ¬ localOrder x x) : False :=
  strict a (trans (orderAB ab) (trans (orderBC bc) (orderCA ca)))

def ringEdge (size : Nat) (a b : Fin size) : Bool :=
  (a.val + 1) % size == b.val

example : ringEdge 4 0 1 && ringEdge 4 1 2 && ringEdge 4 2 3 && ringEdge 4 3 0 := by decide
example : !(ringEdge 4 0 2 || ringEdge 4 2 0 || ringEdge 4 1 3 || ringEdge 4 3 1) := by decide
example : ringEdge 3 0 1 && ringEdge 3 1 2 && ringEdge 3 2 0 := by decide

-- For the four triples of a four-vertex clique, every triangle is covered.
def missingVertex (triple vertex : Fin 4) : Bool := triple != vertex

example :
    let vertices := List.ofFn (fun v : Fin 4 => v)
    vertices.all (fun a => vertices.all (fun b => vertices.all (fun c =>
      vertices.any (fun triple =>
        missingVertex triple a && missingVertex triple b && missingVertex triple c)))) = true := by
  decide

#print axioms chordShortens
#print axioms commonOrderExcludesTriangle

end Kernel0.Substrate.LocalOrder
