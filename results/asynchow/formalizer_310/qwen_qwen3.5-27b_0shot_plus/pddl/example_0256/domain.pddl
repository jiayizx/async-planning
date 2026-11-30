(define (domain lose_upper_body_fat)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (step4_done)
    (step1_done)
    (step2_done)
    (step3_done)
    (workout_complete))
  
  (:durative-action do_step4
    :parameters ()
    :duration (= ?duration 1200)
    :condition (and (at start (step_pending step4)))
    :effect (and (at start (not (step_pending step4))) 
                 (at end (step_done step4)) 
                 (at end (step4_done))))
  
  (:durative-action do_step1
    :parameters ()
    :duration (= ?duration 600)
    :condition (and (at start (step_pending step1)) (at start (step4_done)))
    :effect (and (at start (not (step_pending step1))) 
                 (at end (step_done step1)) 
                 (at end (step1_done))))
  
  (:durative-action do_step2
    :parameters ()
    :duration (= ?duration 900)
    :condition (and (at start (step_pending step2)) (at start (step4_done)))
    :effect (and (at start (not (step_pending step2))) 
                 (at end (step_done step2)) 
                 (at end (step2_done))))
  
  (:durative-action do_step3
    :parameters ()
    :duration (= ?duration 600)
    :condition (and (at start (step_pending step3)) (at start (step4_done)))
    :effect (and (at start (not (step_pending step3))) 
                 (at end (step_done step3)) 
                 (at end (step3_done))
                 (at end (workout_complete))))
)