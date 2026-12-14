; Selection-only frame including explicit claim binding and settlement.
; Does not assert refinement of the SQLite owner or extend the composition
; model's other operations. The native and exploration controls do that separately.
(set-logic ALL)
(declare-datatype View ((view (p Int) (q Int) (values (Array Int Int))
                            (receipts (Array Int Int)) (claim Int) (settled Bool))))
(declare-const before View)
(declare-const target Int)
(assert (and (<= 0 (p before)) (< (p before) target) (<= target 2) (= (q before) 3)))
(assert (>= (claim before) 0)) ; an existing active or settled claim
(define-fun select-p () View
  (view target (q before) (values before) (receipts before) (claim before) (settled before)))
(define-fun without-p ((v View)) View
  (view (p before) (q v) (values v) (receipts v) (claim v) (settled v)))
; Correct complete frame violation is impossible.
(push 1)
(assert (distinct (without-p select-p) before))
(check-sat)
(pop 1)
; Auto-settling an active claim violates the frame.
(push 1)
(assert (not (settled before)))
(assert (distinct (without-p (view target (q before) (values before) (receipts before) (claim before) true)) before))
(check-sat)
(pop 1)
; Dropping a settled claim's disposition also violates the frame.
(push 1)
(assert (settled before))
(assert (distinct (without-p (view target (q before) (values before) (receipts before) (claim before) false)) before))
(check-sat)
(pop 1)
; Direct 0->2 is a valid target, with no intermediate selected route.
(push 1)
(assert (= (p before) 0))
(assert (= target 2))
(assert (= (p select-p) 2))
(check-sat)
(pop 1)
