(define (problem sun_protection_task)
  (:domain sun_protection)
  (:objects
    step1 step2 step3 step4 - step
  )
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (step_pending step4)
  )
  (:goal
    (and
      (step_done step1)
      (step_done step2)
      (step_done step3)
      (step_done step4)
      (clothing_tested)
      (sunglasses_worn)
      (hat_worn)
      (clothing_worn)
    )
  )
)
