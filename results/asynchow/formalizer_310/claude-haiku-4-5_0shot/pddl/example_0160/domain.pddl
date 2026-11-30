(define (domain flight-bump-reaction)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (speak_with_agent_done)
    (flight_confirmed)
    (reimbursement_requested)
    (vouchers_requested)
  )
  (:durative-action speak_with_agent
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (speak_with_agent_done))
    )
  )
  (:durative-action confirm_flight
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and
      (at start (step_pending ?s))
      (at start (speak_with_agent_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (flight_confirmed))
    )
  )
  (:durative-action request_reimbursement
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (speak_with_agent_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (reimbursement_requested))
    )
  )
  (:durative-action request_vouchers
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (speak_with_agent_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (vouchers_requested))
    )
  )
)
