(define (domain cure-skin-rash)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (visit_doctor_done)
    (apply_cream_done)
    (take_antihistamine_done)
    (try_antifungal_done)
  )
  (:durative-action visit_doctor
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (visit_doctor_done))
    )
  )
  (:durative-action apply_cream
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (visit_doctor_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (apply_cream_done))
    )
  )
  (:durative-action take_antihistamine
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and
      (at start (step_pending ?s))
      (at start (visit_doctor_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (take_antihistamine_done))
    )
  )
  (:durative-action try_antifungal
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and
      (at start (step_pending ?s))
      (at start (visit_doctor_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (try_antifungal_done))
    )
  )
)
