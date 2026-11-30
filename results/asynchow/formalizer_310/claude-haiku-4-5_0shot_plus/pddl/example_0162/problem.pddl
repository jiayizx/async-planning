(define (problem name-change-divorce-prob)
  (:domain name-change-divorce)
  (:objects
    step1 - step
  )
  (:init
    (step_pending step1)
  )
  (:goal (and
    (step_done step1)
    (petition_filed)
    (ss_card_changed)
    (drivers_license_changed)
    (passport_changed)
  ))
)
