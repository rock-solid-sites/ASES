; Selection transition and frame lemma including explicit claim binding and settlement.
; Checks both target assignment (p = target) and preservation of (q, values, receipts, claim, settled).
; Does not assert refinement of the SQLite owner; native and exploration controls do that separately.
(set-logic ALL)
(declare-datatype View ((view (p Int) (q Int) (values (Array Int Int))
                            (receipts (Array Int Int)) (claim Int) (settled Bool))))
(declare-const before View)
(declare-const target Int)
(assert (and (<= 0 (p before)) (< (p before) target) (<= target 2) (= (q before) 3)))
(assert (>= (claim before) 0)) ; an existing active or settled claim
(define-fun expected-after () View
  (view target (q before) (values before) (receipts before) (claim before) (settled before)))
(define-fun select-p () View
  (view target (q before) (values before) (receipts before) (claim before) (settled before)))
; 01 Correct selection matches full post-state (p = target and unchanged frame).
(push 1)
(set-info :status unsat)
(assert (distinct select-p expected-after))
(check-sat)
(pop 1)
; 02 No-op selection mutant (p unchanged) violates post-state.
(push 1)
(set-info :status sat)
(assert (distinct before expected-after))
(check-sat)
(pop 1)
; 03 Wrong-intermediate-route mutant (0->1 instead of 0->2) violates post-state.
(push 1)
(set-info :status sat)
(assert (and (= (p before) 0) (= target 2)))
(assert (distinct (view 1 (q before) (values before) (receipts before) (claim before) (settled before))
                  expected-after))
(check-sat)
(pop 1)
; 04 Auto-settling an active claim violates the frame.
(push 1)
(set-info :status sat)
(assert (not (settled before)))
(assert (distinct (view target (q before) (values before) (receipts before) (claim before) true)
                  expected-after))
(check-sat)
(pop 1)
; 05 Dropping a settled claim's disposition also violates the frame.
(push 1)
(set-info :status sat)
(assert (settled before))
(assert (distinct (view target (q before) (values before) (receipts before) (claim before) false)
                  expected-after))
(check-sat)
(pop 1)
; 06 Direct 0->2 is a valid target, with no intermediate selected route.
(push 1)
(set-info :status sat)
(assert (= (p before) 0))
(assert (= target 2))
(assert (= (p select-p) 2))
(check-sat)
(pop 1)
