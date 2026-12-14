; Preliminary G2/G3 discriminator for the guarded continuing-owner candidate.
; 0 = X, 1 = Y, 2 = Z at position P; 3 = the unchanged bearer at Q.
; Actual cuts 0, 1, 2 are before replacement, X->Y, and Y->Z.
; This checks a single protected decision in each cut, not native provenance,
; durability, exclusivity across records, or full Work Unit trace refinement.
(set-logic QF_LIA)
(declare-const position Int)
(declare-const origin Int)
(declare-const carried-origin Int)
(declare-const ingress-cut Int)
(declare-const effect-cut Int)
(declare-const recovered-cut Int)
(declare-const operation-lawful Bool)
(declare-const key-accepted Bool)
(declare-const exact-binding Bool)
(declare-const authorized-to-observe Bool)

(assert (and (<= 0 position) (<= position 1)))
(assert (and (<= 0 origin) (<= origin 3)))
(assert (and (<= 0 carried-origin) (<= carried-origin 3)))
(assert (and (<= 0 ingress-cut) (<= ingress-cut effect-cut) (<= effect-cut 2)))
(assert (and (<= 0 recovered-cut) (<= recovered-cut effect-cut)))

(define-fun current ((p Int) (source Int) (cut Int)) Bool
  (ite (= p 0) (= source cut) (= source 3)))
(define-fun fresh-lawful () Bool
  (and operation-lawful (not key-accepted)))
(define-fun reference-first-effect () Bool
  (and fresh-lawful (current position origin effect-cut)))
(define-fun tagged-first-effect () Bool
  (and fresh-lawful (current position carried-origin effect-cut)))
(define-fun route-opened () Bool
  (ite (= position 0) (<= origin effect-cut) (= origin 3)))
(define-fun route-closed () Bool
  (and (= position 0) (< origin effect-cut)))
(define-fun structural-first-effect () Bool
  (and fresh-lawful route-opened (not route-closed)))
(define-fun historical-reply () Bool
  (and key-accepted exact-binding authorized-to-observe))

; 01: faithful origin survives the relay. Expected unsat.
(push 1)
(assert (= carried-origin origin))
(assert (distinct tagged-first-effect reference-first-effect))
(check-sat)
(pop 1)

; 02: provisioned routes reach the normalized sink only while open,
; including any earlier delivery. Expected unsat.
(push 1)
(assert (distinct structural-first-effect reference-first-effect))
(check-sat)
(pop 1)

; 03: a pre-handover eligibility check is used at the later effect.
; Expected sat: X can be eligible at ingress, ineligible at the effect.
(push 1)
(assert (= position 0))
(assert (= effect-cut 1))
(assert fresh-lawful)
(assert (current position origin ingress-cut))
(assert (not reference-first-effect))
(check-sat)
(pop 1)

; 04: Y->Z is visible but an old buffered offer is treated as a Z offer.
; Expected sat.
(push 1)
(assert (= position 0))
(assert (= origin 0))
(assert (= effect-cut 2))
(assert (= carried-origin effect-cut))
(assert tagged-first-effect)
(assert (not reference-first-effect))
(check-sat)
(pop 1)

; 05: a formerly opened route stays capable of delivering after its cut.
; Expected sat when structural closure is removed.
(push 1)
(assert (= position 0))
(assert (= effect-cut 2))
(assert (= origin 0))
(assert fresh-lawful)
(assert route-opened)
(assert route-closed)
(assert (not reference-first-effect))
(check-sat)
(pop 1)

; 06: stale currentness evidence after restart is used for a fresh offer.
; Expected sat under the faulty recovered-cut decision.
(push 1)
(assert (= position 0))
(assert (= origin 0))
(assert (= effect-cut 1))
(assert fresh-lawful)
(assert (current position origin recovered-cut))
(assert (not reference-first-effect))
(check-sat)
(pop 1)

; 07: X can commit before replacement. Expected sat.
(push 1)
(assert (= position 0))
(assert (= origin 0))
(assert (= effect-cut 0))
(assert reference-first-effect)
(assert structural-first-effect)
(check-sat)
(pop 1)

; 08: Y can commit after replacement. Expected sat.
(push 1)
(assert (= position 0))
(assert (= origin 1))
(assert (= effect-cut 1))
(assert reference-first-effect)
(assert structural-first-effect)
(check-sat)
(pop 1)

; 09: Q can commit with the original bearer after two changes at P.
; Expected sat.
(push 1)
(assert (= position 1))
(assert (= origin 3))
(assert (= effect-cut 2))
(assert reference-first-effect)
(assert structural-first-effect)
(check-sat)
(pop 1)

; 10: an exact authorized historical reply cannot append a fresh effect.
; Expected unsat.
(push 1)
(assert historical-reply)
(assert (or reference-first-effect tagged-first-effect structural-first-effect))
(check-sat)
(pop 1)

; 11: the accepted X history remains eligible for observation after X->Y->Z.
; Expected sat with no new effect and no current authority for X.
(push 1)
(assert (= position 0))
(assert (= origin 0))
(assert (= effect-cut 2))
(assert (not (current position origin effect-cut)))
(assert historical-reply)
(assert (not reference-first-effect))
(check-sat)
(pop 1)
