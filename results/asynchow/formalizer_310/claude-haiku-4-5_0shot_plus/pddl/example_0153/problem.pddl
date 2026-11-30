(define (problem boyfriend-move-in-prob)
  (:domain boyfriend-move-in)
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
    (discuss_relationship_done)
    (respect_space_done)
    (discuss_finances_done)
  ))
)
