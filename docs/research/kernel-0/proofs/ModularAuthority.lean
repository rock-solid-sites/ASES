import Lean

/-! Exact decomposition using a module's least local closure contract. -/

namespace Kernel0.ModularAuthority

def Included {Atom : Type} (first second : Atom → Prop) : Prop :=
  ∀ atom, first atom → second atom

structure Module (Public Private : Type) where
  closed : (Public → Prop) → (Private → Prop) → Prop
  exposed : (Public → Prop) → Public → Prop
  hidden : (Public → Prop) → Private → Prop
  includesSeed : ∀ seeds, Included seeds (exposed seeds)
  saturation : ∀ seeds, closed (exposed seeds) (hidden seeds)
  least : ∀ {seeds present inside}, Included seeds present → closed present inside →
    Included (exposed seeds) present ∧ Included (hidden seeds) inside

def GloballyClosed {Public Index : Type} {Private : Index → Type}
    (modules : (index : Index) → Module Public (Private index))
    (public : Public → Prop) (privateFacts : (index : Index) → Private index → Prop) : Prop :=
  ∀ index, (modules index).closed public (privateFacts index)

def ClosedSummary {Public Index : Type} {Private : Index → Type}
    (modules : (index : Index) → Module Public (Private index))
    (public : Public → Prop) : Prop :=
  ∀ index, Included ((modules index).exposed public) public

theorem closed_global_state_has_closed_interface
    {Public Index : Type} {Private : Index → Type}
    (modules : (index : Index) → Module Public (Private index))
    {public : Public → Prop} {privateFacts : (index : Index) → Private index → Prop}
    (closed : GloballyClosed modules public privateFacts) :
    ClosedSummary modules public :=
  fun index => ((modules index).least (fun _ fact => fact) (closed index)).1

theorem closed_interface_lifts_to_local_closures
    {Public Index : Type} {Private : Index → Type}
    (modules : (index : Index) → Module Public (Private index))
    {public : Public → Prop} (closed : ClosedSummary modules public) :
    GloballyClosed modules public (fun index => (modules index).hidden public) := by
  intro index
  have same : (modules index).exposed public = public := by
    funext atom
    exact propext ⟨closed index atom, (modules index).includesSeed public atom⟩
  have locallyClosed := (modules index).saturation public
  rw [same] at locallyClosed
  exact locallyClosed

theorem least_public_closure_lifts_to_least_global_closure
    {Public Index : Type} {Private : Index → Type}
    (modules : (index : Index) → Module Public (Private index))
    (roots selected : Public → Prop)
    (selectedClosed : ClosedSummary modules selected)
    (least : ∀ other, Included roots other → ClosedSummary modules other → Included selected other) :
    GloballyClosed modules selected (fun index => (modules index).hidden selected) ∧
    ∀ candidate privateFacts, Included roots candidate →
      GloballyClosed modules candidate privateFacts →
      Included selected candidate ∧
      ∀ index, Included ((modules index).hidden selected) (privateFacts index) := by
  constructor
  · exact closed_interface_lifts_to_local_closures modules selectedClosed
  · intro candidate privateFacts includesRoots candidateClosed
    have publicIncluded := least candidate includesRoots
      (closed_global_state_has_closed_interface modules candidateClosed)
    exact ⟨publicIncluded, fun index =>
      ((modules index).least publicIncluded (candidateClosed index)).2⟩

#print axioms closed_global_state_has_closed_interface
#print axioms closed_interface_lifts_to_local_closures
#print axioms least_public_closure_lifts_to_least_global_closure

end Kernel0.ModularAuthority
