(define (problem government-assistance-problem)
  (:domain government-assistance)
  (:objects
    step1 step2 step3 - step
  )
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
  )
  (:goal (and
    (step_done step1)
    (step_done step2)
    (step_done step3)
    (fafsa_completed)
    (pell_grant_applied)
    (fseog_applied)
  )
  )
)
