(define (domain language_learning)
  (:requirements :durative-actions :typing)
  
  (:types learning_step)
  
  (:predicates 
    (step_pending ?s - learning_step)
    (step_done ?s - learning_step)
    (step1_done)
    (step2_done)
    (step3_done)
    (step4_done)
    (step5_done))
  
  (:durative-action look_for_classes
    :parameters (?s - learning_step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (step1_done))))
  
  (:durative-action call_to_enroll
    :parameters (?s - learning_step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (step1_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (step2_done))))
  
  (:durative-action attend_class
    :parameters (?s - learning_step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)) (at start (step2_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (step3_done))))
  
  (:durative-action wait_for_class
    :parameters (?s - learning_step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s)) (at start (step2_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (step4_done))))
  
  (:durative-action practice_at_home
    :parameters (?s - learning_step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)) (at start (step3_done)) (at start (step4_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (step5_done))))
)