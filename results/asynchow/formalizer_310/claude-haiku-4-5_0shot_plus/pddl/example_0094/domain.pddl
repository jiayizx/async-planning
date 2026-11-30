(define (domain varsity-start)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (play_jv_done)
    (train_summer_done)
    (confess_commitment_done)
    (show_skills_done)
    (receive_varsity_done)
    (perform_preseason_done)
    (head_to_field_done)
  )
  (:durative-action play_jv
    :parameters (?s - step)
    :duration (= ?duration 31536000)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (play_jv_done))
    )
  )
  (:durative-action train_summer
    :parameters (?s - step)
    :duration (= ?duration 7776000)
    :condition (and
      (at start (step_pending ?s))
      (at start (play_jv_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (train_summer_done))
    )
  )
  (:durative-action confess_commitment
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (play_jv_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (confess_commitment_done))
    )
  )
  (:durative-action show_skills
    :parameters (?s - step)
    :duration (= ?duration 259200)
    :condition (and
      (at start (step_pending ?s))
      (at start (train_summer_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (show_skills_done))
    )
  )
  (:durative-action receive_varsity
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (confess_commitment_done))
      (at start (perform_preseason_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (receive_varsity_done))
    )
  )
  (:durative-action perform_preseason
    :parameters (?s - step)
    :duration (= ?duration 10800)
    :condition (and
      (at start (step_pending ?s))
      (at start (show_skills_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (perform_preseason_done))
    )
  )
  (:durative-action head_to_field
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (receive_varsity_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (head_to_field_done))
    )
  )
)
