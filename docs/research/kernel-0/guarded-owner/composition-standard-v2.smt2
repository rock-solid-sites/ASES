; One guarded owner with arbitrary Int-indexed positions and keys.
; The reference names abstract commits; the candidate stages a complete View
; and publishes it only at the durable cut. Fixed ingress is a premise here.
(set-logic ALL)
(declare-datatype Key ((key (position Int) (serial Int))))
(declare-datatype Receipt ((empty) (record (origin Int) (operation Int) (value Int))))
(declare-datatype View ((view (current (Array Int Int))
                            (private (Array Int Int))
                            (free Int)
                            (history (Array Key Receipt)))))

(declare-const before View)
(declare-const offered Key)
(declare-const other-key Key)
(declare-const other-position Int)
(declare-const bearer Int)
(declare-const carried Int)
(declare-const op Int)
(declare-const expected-old Int)
(declare-const replacement Int)
(declare-const is-provisioned Bool)
(declare-const manager Bool)
(declare-const observation Bool)
(declare-const qualified Bool)
; 0 offer, 1 replacement, 2 historical read
(declare-const action Int)
; 0 ordinary completion, 1 interruption before publish, 2 publish + lost reply.
(declare-const cut Int)
(assert (and (<= 0 action) (<= action 2) (<= 0 cut) (<= cut 2)))

(define-fun p () Int (position offered))
(define-fun existing () Receipt (select (history before) offered))
(define-fun same-offer () Bool
  (and ((_ is record) existing) (= (origin existing) bearer) (= (operation existing) op)))
(define-fun selection-lawful () Bool
  (and manager is-provisioned (= expected-old (select (current before) p))
       (> replacement expected-old)))
(define-fun worker-lawful () Bool
  (or (= op 0) (and (= op 1) (> (free before) 0))))
(define-fun abstract-use () Bool
  (and qualified (= action 0) (= existing empty)
       (= bearer (select (current before) p)) worker-lawful))
(define-fun abstract-select () Bool
  (and qualified (= action 1) selection-lawful))
(define-fun durable () Bool (distinct cut 1))
(define-fun use-commits () Bool (and durable abstract-use))
(define-fun replacement-commits () Bool (and durable abstract-select))
(define-fun observed-value () Int
  (ite (= op 0) (+ 1 (select (private before) p)) (- (free before) 1)))

(define-fun reference () View
  (view (ite replacement-commits (store (current before) p replacement) (current before))
        (ite (and use-commits (= op 0))
             (store (private before) p observed-value)
             (private before))
        (ite (and use-commits (= op 1)) observed-value (free before))
        (ite use-commits (store (history before) offered (record bearer op observed-value))
             (history before))))

(define-fun stage-use ((state View) (request Key) (route Int) (effect Int)) View
  (let ((target (position request)))
    (let ((local (= effect 0))
          (incremented (+ (select (private state) target) 1))
          (remaining (- (free state) 1)))
      (view (current state)
            (ite local (store (private state) target incremented) (private state))
            (ite local (free state) remaining)
            (store (history state) request (record route effect
                                                  (ite local incremented remaining)))))))
(define-fun can-stage-use () Bool
  (and (= action 0) ((_ is empty) existing)
       (= (select (current before) p) carried)
       (ite (= op 1) (>= (free before) 1) (= op 0))))
(define-fun can-stage-replacement () Bool
  (and (= action 1) manager (= (select (current before) p) expected-old)
       (< expected-old replacement) is-provisioned))
(define-fun staged () View
  (ite can-stage-use (stage-use before offered carried op)
    (ite can-stage-replacement
      (view (store (current before) p replacement) (private before) (free before) (history before))
      before)))
(define-fun selected () View (ite (and qualified (distinct cut 1)) staged before))

; Reply codes: 0 refusal, 1 committed, 2 retained, 3 conflict,
; 4 unavailable, 5 unknown, 6 history absent.
(define-fun abstract-reply () Int
  (ite (not qualified) 4
    (ite (= action 2) (ite (not observation) 0 (ite (= existing empty) 6 2))
      (ite (and (= action 0) (distinct existing empty))
        (ite (and same-offer observation) 2 3)
        (ite (or abstract-use abstract-select) (ite (= cut 0) 1 5) 0)))))
(define-fun candidate-reply () Int
  (ite qualified
    (ite (and (= action 2) observation) (ite ((_ is empty) existing) 6 2)
      (ite (and (= action 0) ((_ is record) existing))
        (ite (and observation (= (record carried op (value existing)) existing)) 2 3)
        (ite (or can-stage-use can-stage-replacement) (ite (distinct cut 0) 5 1) 0)))
    4))

; Named queries. Each UNSAT assertion is a universally quantified obligation
; over the unconstrained indexes/inputs, expressed as a search for a violation.
; 01 selected view projection and attributed reply agree under fixed ingress.
(push 1)
(assert (= bearer carried))
(assert (or (distinct reference selected) (distinct abstract-reply candidate-reply)))
(set-info :status unsat)
(check-sat)
(pop 1)
; 02 shared-resource invariant is inductive for any tracked key.
(push 1)
(assert (and (<= 0 (free before)) (<= (free before) 1)))
(assert (not (and (<= 0 (free selected)) (<= (free selected) 1))))
(set-info :status unsat)
(check-sat)
(pop 1)
; 03 Q remains selected and its private value stays fixed outside the footprint.
(push 1)
(assert (distinct p other-position))
(assert (or (distinct (select (current selected) other-position)
                      (select (current before) other-position))
            (distinct (select (private selected) other-position)
                      (select (private before) other-position))))
(set-info :status unsat)
(check-sat)
(pop 1)
; 04 every previously accepted binding persists, even at the offered key.
(push 1)
(assert (distinct (select (history before) other-key) empty))
(assert (distinct (select (history selected) other-key) (select (history before) other-key)))
(set-info :status unsat)
(check-sat)
(pop 1)
; 05 denied, conflict, historical lookup, unavailability and replay write nothing.
(push 1)
(assert (and (distinct candidate-reply 1) (distinct candidate-reply 5)))
(assert (distinct selected before))
(set-info :status unsat)
(check-sat)
(pop 1)
; 06 interrupted before publish, or no qualified selected state, cannot commit.
(push 1)
(assert (or (= cut 1) (not qualified)))
(assert (distinct selected before))
(set-info :status unsat)
(check-sat)
(pop 1)
; 07 a lost response after publish leaves the exact receipt for the actual effect.
(push 1)
(assert (= cut 2))
(assert qualified)
(assert can-stage-use)
(assert (or (distinct candidate-reply 5)
            (distinct (select (history selected) offered) (record carried op observed-value))))
(set-info :status unsat)
(check-sat)
(pop 1)
; 08 a prior reservation of the sole capacity excludes a second shared effect.
(push 1)
(assert (and (= (free before) 0) (= action 0) (= op 1)))
(assert (distinct selected before))
(set-info :status unsat)
(check-sat)
(pop 1)
; 09 mutation: restamping the delayed origin grants a reachable wrong effect.
(push 1)
(assert (and (= action 0) (= cut 0) qualified (= existing empty) (= op 0)
             (= carried (select (current before) p)) (distinct bearer carried)))
(assert (distinct selected reference))
(set-info :status sat)
(check-sat)
(pop 1)
; 10 mutation: publishing at prepare (ignoring cut=1 interruption) diverges from selected.
(define-fun publish-at-prepare () View
  (ite qualified staged before))
(push 1)
(set-info :status sat)
(assert (and qualified (= cut 1) can-stage-use))
(assert (distinct selected publish-at-prepare))
(check-sat)
(pop 1)
; 11a original: lawful replacement unconditionally preserves other-position Q.
(define-fun frame-premises () Bool
  (and qualified (= cut 0) can-stage-replacement (distinct p other-position)))
(define-fun reset-other () View
  (ite (and qualified (= cut 0) can-stage-replacement)
       (view (store (store (current before) other-position replacement) p replacement)
             (private before) (free before) (history before))
       selected))
(push 1)
(set-info :status unsat)
(assert frame-premises)
(assert (distinct (select (current selected) other-position)
                  (select (current reference) other-position)))
(check-sat)
(pop 1)
; 11b actual mutant: overwrite other-position alongside p (portable SMT-LIB 2.6 store).
(push 1)
(set-info :status sat)
(assert (and frame-premises
             (distinct replacement (select (current before) other-position))))
(assert (distinct (select (current reset-other) other-position)
                  (select (current reference) other-position)))
(check-sat)
(pop 1)
; 12 positive: a fresh lawful current use commits and a later request may read it.
(push 1)
(assert (and qualified (= cut 0) (= bearer carried) can-stage-use observation))
(assert (and (= candidate-reply 1) (distinct selected before)
             (distinct (select (history selected) offered) empty)))
(set-info :status sat)
(check-sat)
(pop 1)
