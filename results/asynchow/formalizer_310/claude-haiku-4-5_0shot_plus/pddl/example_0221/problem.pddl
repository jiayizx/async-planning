(define (problem annualize-quarterly-return-prob)
  (:domain annualize-quarterly-return)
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
    (quarterly_report_obtained)
    (quarterly_rate_found)
    (time_periods_calculated)
  )
  )
)
