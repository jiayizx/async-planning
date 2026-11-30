(define (domain eyebrow_exfoliation)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (sanitize_done)
    (cleanser_applied)
    (brows_rubbed)
    (brows_rinsed)
  )
  (:durative-action sanitize_toothbrush
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (sanitize_done))
    )
  )
  (:durative-action apply_cleanser
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and
      (at start (step_pending ?s))
      (at start (sanitize_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (cleanser_applied))
    )
  )
  (:durative-action rub_brows
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (cleanser_applied))
      (at start (brows_rinsed))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (brows_rubbed))
    )
  )
  (:durative-action rinse_brows
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (brows_rinsed))
    )
  )
)
