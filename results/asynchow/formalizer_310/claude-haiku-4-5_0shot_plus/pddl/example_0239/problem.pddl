(define (problem hello_kitty_party_problem)
  (:domain hello_kitty_party)
  (:objects
    step1 step2 step3 step4 step5 - step
  )
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (step_pending step4)
    (step_pending step5)
  )
  (:goal
    (and
      (step_done step1)
      (step_done step2)
      (step_done step3)
      (step_done step4)
      (step_done step5)
      (step1_done)
      (step2_done)
      (step3_done)
      (step4_done)
      (step5_done)
    )
  )
)
