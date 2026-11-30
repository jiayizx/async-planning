(define (domain reference-numeric-style)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (ask_instructor_done)
    (number_individually_done)
    (number_alphabetically_done)
    (referencing_complete)
  )
  (:durative-action ask_instructor
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (ask_instructor_done))
    )
  )
  (:durative-action number_individually
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (ask_instructor_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (number_individually_done))
    )
  )
  (:durative-action number_alphabetically
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and
      (at start (step_pending ?s))
      (at start (ask_instructor_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (number_alphabetically_done))
    )
  )
)
