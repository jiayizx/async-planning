(define (problem straight_as_problem)
  (:domain straight_as)
  (:objects
    step1 step2 step3 step4 step5 step6 - step
  )
  (:init
    (step1_pending)
    (step2_pending)
    (step3_pending)
    (step4_pending)
    (step5_pending)
    (step6_pending)
  )
  (:goal (and
    (step1_done)
    (step2_done)
    (step3_done)
    (step4_done)
    (step5_done)
    (step6_done)
    (straight_as_achieved)
  ))
)
