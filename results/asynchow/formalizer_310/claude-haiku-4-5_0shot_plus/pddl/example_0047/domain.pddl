(define (domain hairstyle-planning)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (ask_opinions_done)
    (browse_styles_done)
    (snapshot_obtained)
    (appointment_made)
    (driven_to_salon)
    (discussion_completed)
  )
  (:durative-action ask_opinions
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (ask_opinions_done))
    )
  )
  (:durative-action browse_styles
    :parameters (?s - step)
    :duration (= ?duration 7200)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (browse_styles_done))
    )
  )
  (:durative-action get_snapshot
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (ask_opinions_done))
      (at start (browse_styles_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (snapshot_obtained))
    )
  )
  (:durative-action make_appointment
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (snapshot_obtained))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (appointment_made))
    )
  )
  (:durative-action drive_to_salon
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (appointment_made))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (driven_to_salon))
    )
  )
  (:durative-action discuss_with_designer
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (driven_to_salon))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (discussion_completed))
    )
  )
)
