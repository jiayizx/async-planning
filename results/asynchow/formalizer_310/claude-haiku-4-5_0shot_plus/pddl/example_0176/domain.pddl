(define (domain lower_androgen_levels)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (step1_complete)
    (step2_complete)
    (step3_complete)
    (step4_complete)
  )
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 1209600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (step1_complete))
    )
  )
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 7257600)
    :condition (and
      (at start (step_pending ?s))
      (at start (step1_complete))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (step2_complete))
    )
  )
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 14515200)
    :condition (and
      (at start (step_pending ?s))
      (at start (step1_complete))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (step3_complete))
    )
  )
  (:durative-action do_step4
    :parameters (?s - step)
    :duration (= ?duration 14515200)
    :condition (and
      (at start (step_pending ?s))
      (at start (step1_complete))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (step4_complete))
    )
  )
)
