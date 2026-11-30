(define (problem make_felt_animals)
  (:domain felt_animals)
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
    (pattern_downloaded)
    (felt_bought)
    (supplies_gathered)
  ))
)
