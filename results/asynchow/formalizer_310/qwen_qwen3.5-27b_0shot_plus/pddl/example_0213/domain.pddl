(define (domain cookie_making)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (oven_preheated)
    (flour_combined)
    (sugars_blended)
    (dough_mixed)
    (dough_portioned))
  
  (:durative-action preheat_oven
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (oven_preheated))))
  
  (:durative-action combine_flour
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (flour_combined))))
  
  (:durative-action blend_sugars
    :parameters (?s - step)
    :duration (= ?duration 240)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sugars_blended))))
  
  (:durative-action mix_dough
    :parameters (?s - step)
    :duration (= ?duration 360)
    :condition (and (at start (step_pending ?s))
                    (at start (flour_combined))
                    (at start (sugars_blended)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (dough_mixed))))
  
  (:durative-action portion_dough
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s))
                    (at start (dough_mixed)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (dough_portioned))))
)