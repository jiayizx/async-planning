(define (domain munchlax-evolution)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (catch_cinccino_done)
    (trade_munchlax_done)
    (raise_friendship_done)
    (use_rare_candy_done)
  )
  (:durative-action catch_cinccino
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (catch_cinccino_done))
    )
  )
  (:durative-action trade_munchlax
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (catch_cinccino_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (trade_munchlax_done))
    )
  )
  (:durative-action raise_friendship
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (trade_munchlax_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (raise_friendship_done))
    )
  )
  (:durative-action use_rare_candy
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (trade_munchlax_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (use_rare_candy_done))
    )
  )
)
