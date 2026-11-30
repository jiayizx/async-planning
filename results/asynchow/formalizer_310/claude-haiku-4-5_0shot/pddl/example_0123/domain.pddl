(define (domain straight_as)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step1_pending)
    (step2_pending)
    (step3_pending)
    (step4_pending)
    (step5_pending)
    (step6_pending)
    (step1_done)
    (step2_done)
    (step3_done)
    (step4_done)
    (step5_done)
    (step6_done)
    (straight_as_achieved)
  )
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 7776000)
    :condition (at start (step1_pending))
    :effect (and
      (at start (not (step1_pending)))
      (at end (step1_done))
    )
  )
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 7776000)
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
    :duration (= ?duration 7776000)
    :condition (and
      (at start (step3_pending))
      (at start (step1_done))
    )
    :effect (and
      (at start (not (step3_pending)))
      (at end (step3_done))
    )
  )
  
  (:durative-action do_step4
    :parameters (?s - step)
    :duration (= ?duration 216000)
    :condition (and
      (at start (step4_pending))
      (at start (step2_done))
      (at start (step3_done))
    )
    :effect (and
      (at start (not (step4_pending)))
      (at end (step4_done))
    )
  )
  
  (:durative-action do_step5
    :parameters (?s - step)
    :duration (= ?duration 144000)
    :condition (and
      (at start (step5_pending))
      (at start (step4_done))
    )
    :effect (and
      (at start (not (step5_pending)))
      (at end (step5_done))
    )
  )
  
  (:durative-action do_step6
    :parameters (?s - step)
    :duration (= ?duration 57600)
    :condition (and
      (at start (step6_pending))
      (at start (step5_done))
    )
    :effect (and
      (at start (not (step6_pending)))
      (at end (step6_done))
      (at end (straight_as_achieved))
    )
  )
)
