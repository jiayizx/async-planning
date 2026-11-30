(define (domain math_learning)
  (:requirements :durative-actions :typing)
  
  (:types - step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (extra_help_done)
    (tutor_done)
    (peer_guidance_done)
    (math_understood))
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (extra_help_done))))
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 7200)
    :condition (and (at start (step_pending ?s)) 
                    (at start (extra_help_done))
                    (at start (tutor_done))
                    (at start (peer_guidance_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (math_understood))))
  
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 10800)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (tutor_done))))
  
  (:durative-action do_step4
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (peer_guidance_done))))
)