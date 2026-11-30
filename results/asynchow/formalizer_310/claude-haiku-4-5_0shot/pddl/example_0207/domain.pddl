(define (domain party-prep)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (schedule_done)
    (groom_done)
    (hair_done)
    (transport_done)
    (party_ready)
  )
  (:durative-action do_schedule
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (schedule_done))
    )
  )
  (:durative-action do_groom
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (schedule_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (groom_done))
    )
  )
  (:durative-action do_hair
    :parameters (?s - step)
    :duration (= ?duration 7200)
    :condition (and
      (at start (step_pending ?s))
      (at start (schedule_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (hair_done))
    )
  )
  (:durative-action do_transport
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and
      (at start (step_pending ?s))
      (at start (schedule_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (transport_done))
    )
  )
  (:durative-action finalize_party
    :parameters (?s - step)
    :duration (= ?duration 0)
    :condition (and
      (at start (groom_done))
      (at start (hair_done))
      (at start (transport_done))
    )
    :effect (and
      (at end (party_ready))
    )
  )
)
