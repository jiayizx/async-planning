(define (problem cure-skin-rash-problem)
  (:domain cure-skin-rash)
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
    (visit_doctor_done)
    (apply_cream_done)
    (take_antihistamine_done)
    (try_antifungal_done)
  ))
)
