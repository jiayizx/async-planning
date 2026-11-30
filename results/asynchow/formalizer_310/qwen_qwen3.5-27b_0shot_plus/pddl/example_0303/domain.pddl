(define (domain watch_compass)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s)
    (step_done ?s)
    (step1_done)
    (step2_done)
    (step3_done)
    (step4_done)
    (step5_done)
    (step6_done)
    (step7_done)
    (step8_done)
    (compass_complete))
  
  (:durative-action do_step1
    :parameters (?duration)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending step1)) (at start (step6_done)))
    :effect (and (at start (not (step_pending step1))) (at end (step_done step1)) (at end (step1_done))))
  
  (:durative-action do_step2
    :parameters (?duration)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending step2)) (at start (step1_done)))
    :effect (and (at start (not (step_pending step2))) (at end (step_done step2)) (at end (step2_done))))
  
  (:durative-action do_step3
    :parameters (?duration)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending step3)) (at start (step2_done)))
    :effect (and (at start (not (step_pending step3))) (at end (step_done step3)) (at end (step3_done)) (at end (compass_complete))))
  
  (:durative-action do_step4
    :parameters (?duration)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending step4)) (at start (step7_done)) (at start (step8_done)))
    :effect (and (at start (not (step_pending step4))) (at end (step_done step4)) (at end (step4_done))))
  
  (:durative-action do_step5
    :parameters (?duration)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending step5)) (at start (step4_done)))
    :effect (and (at start (not (step_pending step5))) (at end (step_done step5)) (at end (step5_done))))
  
  (:durative-action do_step6
    :parameters (?duration)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending step6)) (at start (step5_done)))
    :effect (and (at start (not (step_pending step6))) (at end (step_done step6)) (at end (step6_done))))
  
  (:durative-action do_step7
    :parameters (?duration)
    :duration (= ?duration 60)
    :condition (at start (step_pending step7))
    :effect (and (at start (not (step_pending step7))) (at end (step_done step7)) (at end (step7_done))))
  
  (:durative-action do_step8
    :parameters (?duration)
    :duration (= ?duration 120)
    :condition (at start (step_pending step8))
    :effect (and (at start (not (step_pending step8))) (at end (step_done step8)) (at end (step8_done))))
)