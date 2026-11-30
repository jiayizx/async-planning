(define (problem reference-numeric-style-prob)
  (:domain reference-numeric-style)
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
    (ask_instructor_done)
    (number_individually_done)
    (number_alphabetically_done)
  )
  )
)
