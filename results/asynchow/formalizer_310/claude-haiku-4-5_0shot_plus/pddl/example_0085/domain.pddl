(define (domain child-adoption)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (call_agency_done)
    (id_checks_done)
    (callback_done)
    (meet_child_done)
    (final_checks_done)
    (child_home_done)
  )
  (:durative-action call_adoption_agency
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (call_agency_done))
    )
  )
  (:durative-action pass_identification_checks
    :parameters (?s - step)
    :duration (= ?duration 432000)
    :condition (and
      (at start (step_pending ?s))
      (at start (call_agency_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (id_checks_done))
    )
  )
  (:durative-action wait_for_callback
    :parameters (?s - step)
    :duration (= ?duration 31536000)
    :condition (and
      (at start (step_pending ?s))
      (at start (id_checks_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (callback_done))
    )
  )
  (:durative-action meet_the_child
    :parameters (?s - step)
    :duration (= ?duration 7200)
    :condition (and
      (at start (step_pending ?s))
      (at start (callback_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (meet_child_done))
    )
  )
  (:durative-action pass_final_identity_checks
    :parameters (?s - step)
    :duration (= ?duration 31536000)
    :condition (and
      (at start (step_pending ?s))
      (at start (callback_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (final_checks_done))
    )
  )
  (:durative-action bring_child_home
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and
      (at start (step_pending ?s))
      (at start (meet_child_done))
      (at start (final_checks_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (child_home_done))
    )
  )
)
