import Std

namespace Kernel0.Substrate.StaticTransitionGraph

variable {Node Offer Reply : Type} [DecidableEq Node]

def edge (law : Node → Offer → Node × Reply) (fromNode : Node) (offer : Offer)
    (toNode : Node) (reply : Reply) : Prop :=
  law fromNode offer = (toNode, reply)

def selected (node : Node) (atNode : Node) : Bool := decide (atNode = node)

def transfer (enabled : Node → Bool) (fromNode toNode : Node) : Node → Bool :=
  fun atNode => if atNode = toNode then true else if atNode = fromNode then false else enabled atNode

theorem transferMaintainsSingleSelection (fromNode toNode : Node) :
    transfer (selected fromNode) fromNode toNode = selected toNode := by
  funext atNode
  by_cases atTarget : atNode = toNode
  · simp [transfer, selected, atTarget]
  · by_cases atSource : atNode = fromNode <;> simp [transfer, selected, atTarget, atSource]

theorem matchingEdgeFromSelectedNode (law : Node → Offer → Node × Reply)
    (current claimed destination : Node) (offer : Offer) (reply : Reply)
    (canUse : selected current claimed = true)
    (registered : edge law claimed offer destination reply) :
    law current offer = (destination, reply) := by
  have binds : claimed = current := of_decide_eq_true canUse
  exact binds ▸ registered

omit [DecidableEq Node] in
theorem uniqueEdge (law : Node → Offer → Node × Reply) (node : Node) (offer : Offer)
    {destA destB : Node} {replyA replyB : Reply}
    (first : edge law node offer destA replyA) (second : edge law node offer destB replyB) :
    destA = destB ∧ replyA = replyB := by
  have same := first.symm.trans second
  simpa using same

omit [DecidableEq Node] in
theorem everyOfferHasExactEdge (law : Node → Offer → Node × Reply) (node : Node) (offer : Offer) :
    edge law node offer (law node offer).1 (law node offer).2 := rfl

#print axioms transferMaintainsSingleSelection
#print axioms matchingEdgeFromSelectedNode
#print axioms uniqueEdge
#print axioms everyOfferHasExactEdge

end Kernel0.Substrate.StaticTransitionGraph
