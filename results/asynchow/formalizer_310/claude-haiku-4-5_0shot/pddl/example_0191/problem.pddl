(define (problem sims3-hunger-games-prob)
  (:domain sims3-hunger-games)
  (:objects
    step1 step2 step3 step4 - step
  )
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (step_pending step4)
  )
  (:goal (and
    (step_done step1)
    (step_done step2)
    (step_done step3)
    (step_done step4)
    (sims_created)
    (names_assigned)
    (clothes_assigned)
    (traits_assigned)
  ))
)
