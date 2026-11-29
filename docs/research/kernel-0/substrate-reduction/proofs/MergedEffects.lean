import Std

namespace Kernel0.Substrate.MergedEffects

variable {State Offer : Type}

def next (join : State → State → State) (delta : Offer → State)
    (state : State) (offer : Offer) (accepts : Bool) : State :=
  if accepts then join state (delta offer) else state

def replay (join : State → State → State) (delta : Offer → State)
    (decision : State → Offer → Bool) :
    State → List Offer → List Bool × State
  | state, [] => ([], state)
  | state, offer :: rest =>
    let accepts := decision state offer
    let (replies, final) := replay join delta decision (next join delta state offer accepts) rest
    (accepts :: replies, final)

def guardsAgree (join : State → State → State) (delta : Offer → State)
    (decision : State → Offer → Bool) (sample : State) :
    State → List Offer → Prop
  | _, [] => True
  | state, offer :: rest =>
    decision state offer = decision sample offer ∧
    guardsAgree join delta decision sample (next join delta state offer (decision sample offer)) rest

theorem sameReplayIffGuardsAgree (join : State → State → State) (delta : Offer → State)
    (decision : State → Offer → Bool) (sample state : State) (offers : List Offer) :
    replay join delta decision state offers =
      replay join delta (fun _ offer => decision sample offer) state offers ↔
    guardsAgree join delta decision sample state offers := by
  induction offers generalizing state with
  | nil => simp [replay, guardsAgree]
  | cons offer rest ih =>
    constructor
    · intro same
      have head : decision state offer = decision sample offer := by
        have replyPrefix := congrArg (fun result : List Bool × State => result.1.head?) same
        simpa [replay] using replyPrefix
      refine ⟨head, ?_⟩
      apply (ih _).mp
      have tail := congrArg (fun result : List Bool × State => (result.1.drop 1, result.2)) same
      simpa [Prod.ext_iff, replay, head] using tail
    · rintro ⟨head, restAgree⟩
      have suffix := (ih _).mpr restAgree
      simp only [replay, head, suffix]

-- Two authorized flips commute, but applying their common-predecessor
-- assignment twice as an idempotent merge resolves only one flip.
def flip (bit : Bool) : Bool := !bit

example : flip (flip false) = false ∧ (flip false || flip false) = true := by decide

#print axioms sameReplayIffGuardsAgree

end Kernel0.Substrate.MergedEffects
