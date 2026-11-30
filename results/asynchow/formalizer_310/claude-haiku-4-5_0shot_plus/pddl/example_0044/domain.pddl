(define (domain school-musical)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (signup_done)
    (audition_done)
    (picked_done)
    (rehearse_part_done)
    (show_up_done)
    (rehearse_group_done)
    (musical_complete)
  )
  
  (:durative-action do_signup
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (signup_done))
    )
  )
  
  (:durative-action do_audition
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (signup_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (audition_done))
    )
  )
  
  (:durative-action do_picked
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (audition_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (picked_done))
    )
  )
  
  (:durative-action do_rehearse_part
    :parameters (?s - step)
    :duration (= ?duration 432000)
    :condition (and
      (at start (step_pending ?s))
      (at start (picked_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (rehearse_part_done))
    )
  )
  
  (:durative-action do_rehearse_group
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and
      (at start (step_pending ?s))
      (at start (picked_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (rehearse_group_done))
    )
  )
  
  (:durative-action do_show_up
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (rehearse_part_done))
      (at start (rehearse_group_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (show_up_done))
      (at end (musical_complete))
    )
  )
)
