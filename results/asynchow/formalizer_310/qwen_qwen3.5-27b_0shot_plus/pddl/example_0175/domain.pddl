(define (domain pregnancy_detection)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (step1_done)
    (step2_done)
    (step3_done)
    (step4_done)
    (pregnancy_confirmed))
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 5356800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (step1_done))))
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 8035200)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (step2_done))))
  
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 2678400)
    :condition (and (at start (step_pending ?s)) 
                    (at start (step4_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (step3_done))
                 (at end (pregnancy_confirmed))))
  
  (:durative-action do_step4
    :parameters (?s - step)
    :duration (= ?duration 1209600)
    :condition (and (at start (step_pending ?s)) 
                    (at start (step1_done)) 
                    (at start (step2_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (step4_done))))
)
