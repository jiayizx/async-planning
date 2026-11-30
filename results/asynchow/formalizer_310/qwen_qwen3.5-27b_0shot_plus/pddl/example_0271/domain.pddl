(define (domain wake_up_dream)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (realize_dreaming)
    (watch_worn)
    (mild_technique_done)
    (dreams_prevented)
    (light_stimulus_done)
    (techniques_combined))
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (realize_dreaming))))
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (watch_worn))))
  
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (mild_technique_done))))
  
  (:durative-action do_step4
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (dreams_prevented))))
  
  (:durative-action do_step5
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (light_stimulus_done))))
  
  (:durative-action do_step6
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) 
                    (at start (mild_technique_done)) 
                    (at start (light_stimulus_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (techniques_combined))))
)