import Std

namespace Kernel0.Substrate.EventDriven

variable {State Proposal Reply : Type}

inductive Phase (State Proposal Reply : Type) where
  | idle (current : State)
  | captured (current candidate : State) (proposal : Proposal) (reply : Reply)
  | staged (current candidate : State) (proposal : Proposal) (reply : Reply)

def current : Phase State Proposal Reply → State
  | .idle state | .captured state _ _ _ | .staged state _ _ _ => state

def inspect : Phase State Proposal Reply → Option State
  | .idle state => some state
  | .captured _ _ _ _ | .staged _ _ _ _ => none

inductive Step (resolve : State → Proposal → State × Reply) :
    Phase State Proposal Reply → Option (Proposal × Reply) → Phase State Proposal Reply → Prop
  | capture (state : State) (proposal : Proposal) :
      Step resolve (.idle state) none
        (.captured state (resolve state proposal).1 proposal (resolve state proposal).2)
  | stage (state : State) (proposal : Proposal) :
      Step resolve (.captured state (resolve state proposal).1 proposal (resolve state proposal).2)
        none (.staged state (resolve state proposal).1 proposal (resolve state proposal).2)
  | publish (state : State) (proposal : Proposal) :
      Step resolve (.staged state (resolve state proposal).1 proposal (resolve state proposal).2)
        (some (proposal, (resolve state proposal).2)) (.idle (resolve state proposal).1)

theorem singleStepProjects {resolve : State → Proposal → State × Reply}
    {source target : Phase State Proposal Reply} {label : Option (Proposal × Reply)}
    (move : Step resolve source label target) :
    match label with
    | none => current target = current source
    | some (proposal, reply) => resolve (current source) proposal = (current target, reply) := by
  cases move with
  | capture => rfl
  | stage => rfl
  | publish state proposal => rfl

theorem successfulInspection {phase : Phase State Proposal Reply} {state : State}
    (observed : inspect phase = some state) : state = current phase := by
  cases phase <;> simp_all [inspect, current]

inductive Run (resolve : State → Proposal → State × Reply) :
    Phase State Proposal Reply → List (Proposal × Reply) → Phase State Proposal Reply → Prop
  | stop (phase) : Run resolve phase [] phase
  | silent {start middle finish labels} :
      Step resolve start none middle →
      Run resolve middle labels finish →
      Run resolve start labels finish
  | visible {start middle finish label labels} :
      Step resolve start (some label) middle →
      Run resolve middle labels finish →
      Run resolve start (label :: labels) finish

def replay (resolve : State → Proposal → State × Reply) :
    State → List (Proposal × Reply) → State → Prop
  | start, [], finish => start = finish
  | start, (proposal, reply) :: rest, finish =>
      (resolve start proposal).2 = reply ∧ replay resolve (resolve start proposal).1 rest finish

theorem runProjects {resolve : State → Proposal → State × Reply}
    {start finish : Phase State Proposal Reply} {labels : List (Proposal × Reply)}
    (run : Run resolve start labels finish) :
    replay resolve (current start) labels (current finish) := by
  induction run with
  | stop => rfl
  | silent move _ ih =>
    rw [← singleStepProjects move]
    exact ih
  | @visible start middle finish label labels move _ ih =>
    rcases label with ⟨proposal, reply⟩
    have pair := singleStepProjects move
    change resolve (current start) proposal = (current middle, reply) at pair
    simp only [replay, pair]
    exact ⟨True.intro, ih⟩

def trajectory (resolve : State → Proposal → State × Reply) :
    State → List Proposal → List (Proposal × Reply) × State
  | start, [] => ([], start)
  | start, proposal :: rest =>
      let (candidate, reply) := resolve start proposal
      let (suffix, finish) := trajectory resolve candidate rest
      ((proposal, reply) :: suffix, finish)

theorem finiteInputsLift (resolve : State → Proposal → State × Reply)
    (start : State) (proposals : List Proposal) :
    Run resolve (.idle start) (trajectory resolve start proposals).1
      (.idle (trajectory resolve start proposals).2) := by
  induction proposals generalizing start with
  | nil => exact .stop _
  | cons proposal rest ih =>
    unfold trajectory
    cases outcome : resolve start proposal
    rename_i candidate reply
    have expansion :
        Run resolve (.idle start) ((proposal, reply) :: (trajectory resolve candidate rest).1)
          (.idle (trajectory resolve candidate rest).2) := by
      have h := Run.silent (Step.capture start proposal)
        (Run.silent (Step.stage start proposal)
          (Run.visible (Step.publish start proposal) (ih (resolve start proposal).1)))
      simpa [outcome] using h
    cases next : trajectory resolve candidate rest
    rename_i suffix finish
    simpa [next] using expansion

#print axioms runProjects
#print axioms successfulInspection
#print axioms finiteInputsLift

end Kernel0.Substrate.EventDriven
