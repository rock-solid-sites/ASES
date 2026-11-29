import Std

namespace Kernel0.Substrate.InPlacePublication

variable {Cell Value Offer Reply : Type} [DecidableEq Cell]

abbrev Image (Cell Value : Type) := Cell → Value

inductive Holder (Cell Value Offer : Type)
  | visible (raw : Image Cell Value)
  | installing (prior raw : Image Cell Value) (submitted : Offer)

def view : Holder Cell Value Offer → Image Cell Value
  | .visible raw => raw
  | .installing prior _ _ => prior

def observed : Holder Cell Value Offer → Option (Image Cell Value)
  | .visible raw => some raw
  | .installing _ _ _ => none

def write (raw : Image Cell Value) (cell : Cell) (value : Value) : Image Cell Value :=
  fun location => if location = cell then value else raw location

inductive Change (resolve : Image Cell Value → Offer → Image Cell Value × Reply) :
    Holder Cell Value Offer → Option (Offer × Reply) → Holder Cell Value Offer → Prop
  | close (prior : Image Cell Value) (submitted : Offer) :
      Change resolve (.visible prior) none (.installing prior prior submitted)
  | writeCell (prior raw : Image Cell Value) (submitted : Offer) (cell : Cell) :
      Change resolve (.installing prior raw submitted) none
        (.installing prior (write raw cell ((resolve prior submitted).1 cell)) submitted)
  | lostExecutor (holder : Holder Cell Value Offer) :
      Change resolve holder none holder
  | openCompleted (prior raw : Image Cell Value) (submitted : Offer)
      (completion : raw = (resolve prior submitted).1) :
      Change resolve (.installing prior raw submitted) (some (submitted, (resolve prior submitted).2))
        (.visible raw)

theorem hiddenDoesNotChangeView {resolve : Image Cell Value → Offer → Image Cell Value × Reply}
    {start finish : Holder Cell Value Offer}
    (change : Change resolve start none finish) : view finish = view start := by
  cases change <;> rfl

theorem completedStepExact {resolve : Image Cell Value → Offer → Image Cell Value × Reply}
    {start finish : Holder Cell Value Offer} {offer : Offer} {reply : Reply}
    (change : Change resolve start (some (offer, reply)) finish) :
    resolve (view start) offer = (view finish, reply) := by
  cases change with
  | openCompleted _ _ _ completion =>
    simp only [view, completion]

omit [DecidableEq Cell] in
theorem observableCutExact {holder : Holder Cell Value Offer} {image : Image Cell Value}
    (found : observed holder = some image) : image = view holder := by
  cases holder <;> simp_all [observed, view]

inductive Steps (resolve : Image Cell Value → Offer → Image Cell Value × Reply) :
    Holder Cell Value Offer → List (Offer × Reply) → Holder Cell Value Offer → Prop
  | done (holder) : Steps resolve holder [] holder
  | hidden {a b c labels} : Change resolve a none b → Steps resolve b labels c → Steps resolve a labels c
  | exposed {a b c label labels} : Change resolve a (some label) b →
      Steps resolve b labels c → Steps resolve a (label :: labels) c

def replay (resolve : Image Cell Value → Offer → Image Cell Value × Reply) :
    Image Cell Value → List (Offer × Reply) → Image Cell Value → Prop
  | initial, [], final => initial = final
  | initial, (offer, reply) :: rest, final =>
    (resolve initial offer).2 = reply ∧ replay resolve (resolve initial offer).1 rest final

theorem finiteTraceExact {resolve : Image Cell Value → Offer → Image Cell Value × Reply}
    {start finish : Holder Cell Value Offer} {labels : List (Offer × Reply)}
    (run : Steps resolve start labels finish) :
    replay resolve (view start) labels (view finish) := by
  induction run with
  | done => rfl
  | hidden change _ suffix => simpa [← hiddenDoesNotChangeView change] using suffix
  | @exposed a b c label labels change _ suffix =>
    rcases label with ⟨offer, reply⟩
    simp only [replay, completedStepExact change]
    exact ⟨True.intro, suffix⟩

def install (target : Image Cell Value) :
    Image Cell Value → List Cell → Image Cell Value
  | raw, [] => raw
  | raw, cell :: rest => install target (write raw cell (target cell)) rest

theorem writtenOrUnchanged (target raw : Image Cell Value) (cells : List Cell) (cell : Cell) :
    install target raw cells cell = (if cell ∈ cells then target cell else raw cell) := by
  induction cells generalizing raw with
  | nil => simp [install]
  | cons head rest ih =>
    rw [install, ih]
    by_cases already : cell ∈ rest
    · simp [already]
    · by_cases atHead : cell = head <;> simp [already, atHead, write]

theorem exactWriteFootprint (target raw : Image Cell Value) (cells : List Cell) :
    install target raw cells = target ↔ ∀ cell, raw cell ≠ target cell → cell ∈ cells := by
  constructor
  · intro complete cell changes
    by_cases covered : cell ∈ cells
    · exact covered
    · have same := congrFun complete cell
      rw [writtenOrUnchanged, if_neg covered] at same
      exact False.elim (changes same)
  · intro covers
    funext cell
    by_cases covered : cell ∈ cells
    · simp [writtenOrUnchanged, covered]
    · have equal : raw cell = target cell := by
        apply Classical.byContradiction
        intro changes
        exact covered (covers cell changes)
      simp [writtenOrUnchanged, covered, equal]

theorem completeCoverage (target raw : Image Cell Value) (cells : List Cell)
    (covers : ∀ cell, cell ∈ cells) : install target raw cells = target := by
  funext cell
  simp [writtenOrUnchanged, covers cell]

theorem cellWiseSchedule (resolve : Image Cell Value → Offer → Image Cell Value × Reply)
    (prior raw : Image Cell Value) (offer : Offer) (cells : List Cell) :
    Steps resolve (.installing prior raw offer) []
      (.installing prior (install (resolve prior offer).1 raw cells) offer) := by
  induction cells generalizing raw with
  | nil => exact .done _
  | cons cell rest ih => exact .hidden (.writeCell prior raw offer cell) (ih _)

theorem witnessedPositiveSchedule (resolve : Image Cell Value → Offer → Image Cell Value × Reply)
    (prior : Image Cell Value) (offer : Offer) (cells : List Cell) (covers : ∀ cell, cell ∈ cells) :
    Steps resolve (.visible prior) [(offer, (resolve prior offer).2)] (.visible (resolve prior offer).1) := by
  let installed := install (resolve prior offer).1 prior cells
  have repair := completeCoverage (resolve prior offer).1 prior cells covers
  have finish : Change resolve (.installing prior installed offer)
      (some (offer, (resolve prior offer).2)) (.visible (resolve prior offer).1) := by
    unfold installed
    rw [repair]
    exact .openCompleted _ _ _ rfl
  have writeCells := cellWiseSchedule resolve prior prior offer cells
  have append : ∀ {start final : Holder Cell Value Offer} {labels : List (Offer × Reply)}
      {tag : Offer × Reply}, Steps resolve start labels final →
      ∀ last, Change resolve final (some tag) last → Steps resolve start (labels ++ [tag]) last := by
    intro start final labels tag steps
    induction steps with
    | done => exact fun _ last => .exposed last (.done _)
    | hidden earlier _ tail => exact fun last next => .hidden earlier (tail last next)
    | exposed earlier _ tail => exact fun last next => .exposed earlier (tail last next)
  exact .hidden (.close prior offer) (append writeCells _ finish)

#print axioms hiddenDoesNotChangeView
#print axioms completedStepExact
#print axioms observableCutExact
#print axioms finiteTraceExact
#print axioms witnessedPositiveSchedule
#print axioms exactWriteFootprint

end Kernel0.Substrate.InPlacePublication
