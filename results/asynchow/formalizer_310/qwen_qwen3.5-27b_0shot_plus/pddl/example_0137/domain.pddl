(define (domain identify_hornet)
  (:requirements :durative-actions)
  
  (:predicates 
    (step_pending_step1)
    (step_pending_step2)
    (step_pending_step3)
    (step_done_step1)
    (step_done_step2)
    (step_done_step3)
    (step2_completed)
    (hornet_identified))
  
  (:durative-action do_step1
    :parameters ()
    :duration (= ?duration 300)
    :condition (and (at start (step_pending_step1)) (at start (step2_completed)))
    :effect (and (at start (not (step_pending_step1))) (at end (step_done_step1))))
  
  (:durative-action do_step2
    :parameters ()
    :duration (= ?duration 600)
    :condition (at start (step_pending_step2))
    :effect (and (at start (not (step_pending_step2))) (at end (step_done_step2)) (at end (step2_completed))))
  
  (:durative-action do_step3
    :parameters ()
    :duration (= ?duration 120)
    :condition (and (at start (step_pending_step3)) (at start (step2_completed)))
    :effect (and (at start (not (step_pending_step3))) (at end (step_done_step3)) (at end (hornet_identified))))
)