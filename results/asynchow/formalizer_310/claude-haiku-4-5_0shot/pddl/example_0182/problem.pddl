(define (problem pasta_preparation_problem)
  (:domain pasta_preparation)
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
    (pasta_cooked)
    (olive_oil_garlic_parmesan_done)
    (tomato_sauce_done)
    (salad_done)
  )
  )
)
