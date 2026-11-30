(define (domain take-measurements)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step1_pending)
    (step2_pending)
    (step3_pending)
    (step4_pending)
    (step5_pending)
    (step6_pending)
    (step7_pending)
    (step1_done)
    (step2_done)
    (step3_done)
    (step4_done)
    (step5_done)
    (step6_done)
    (step7_done)
    (measurements_complete)
  )
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step1_pending))
    :effect (and
      (at start (not (step1_pending)))
      (at end (step1_done))
    )
  )
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step2_pending))
      (at start (step1_done))
    )
    :effect (and
      (at start (not (step2_pending)))
      (at end (step2_done))
    )
  )
  
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step3_pending))
    :effect (and
      (at start (not (step3_pending)))
      (at end (step3_done))
    )
  )
  
  (:durative-action do_step4
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step4_pending))
      (at start (step5_done))
    )
    :effect (and
      (at start (not (step4_pending)))
      (at end (step4_done))
    )
  )
  
  (:durative-action do_step5
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (at start (step5_pending))
    :effect (and
      (at start (not (step5_pending)))
      (at end (step5_done))
    )
  )
  
  (:durative-action do_step6
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step6_pending))
    :effect (and
      (at start (not (step6_pending)))
      (at end (step6_done))
    )
  )
  
  (:durative-action do_step7
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (at start (step7_pending))
    :effect (and
      (at start (not (step7_pending)))
      (at end (step7_done))
      (at end (measurements_complete))
    )
  )
)
