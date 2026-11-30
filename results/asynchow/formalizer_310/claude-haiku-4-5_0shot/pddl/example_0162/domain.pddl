(define (domain name-change-divorce)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (petition_filed)
    (ss_card_changed)
    (drivers_license_changed)
    (passport_changed)
  )
  (:durative-action file_petition
    :parameters (?s - step)
    :duration (= ?duration 12960000)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (petition_filed))
    )
  )
  (:durative-action change_ss_card
    :parameters (?s - step)
    :duration (= ?duration 2419200)
    :condition (and
      (at start (step_pending ?s))
      (at start (petition_filed))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (ss_card_changed))
    )
  )
  (:durative-action change_drivers_license
    :parameters (?s - step)
    :duration (= ?duration 3628800)
    :condition (and
      (at start (step_pending ?s))
      (at start (petition_filed))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (drivers_license_changed))
    )
  )
  (:durative-action change_passport
    :parameters (?s - step)
    :duration (= ?duration 3628800)
    :condition (and
      (at start (step_pending ?s))
      (at start (petition_filed))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (passport_changed))
    )
  )
)
