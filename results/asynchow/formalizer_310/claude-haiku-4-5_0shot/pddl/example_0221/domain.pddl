(define (domain annualize-quarterly-return)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (quarterly_report_obtained)
    (quarterly_rate_found)
    (time_periods_calculated)
  )
  (:durative-action obtain_quarterly_report
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (quarterly_report_obtained))
    )
  )
  (:durative-action find_quarterly_rate
    :parameters (?s - step)
    :duration (= ?duration 86400)
    :condition (and
      (at start (step_pending ?s))
      (at start (quarterly_report_obtained))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (quarterly_rate_found))
    )
  )
  (:durative-action calculate_time_periods
    :parameters (?s - step)
    :duration (= ?duration 2592000)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (time_periods_calculated))
    )
  )
)
