(define (domain cookie_baking)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (oven_prepared)
    (banana_mashed)
    (sugar_added)
    (dry_combined)
    (mixture_combined)
    (cookies_scooped)
    (cookies_baked))
  
  (:durative-action preheat_oven
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (oven_prepared))))
  
  (:durative-action mash_banana
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (banana_mashed))))
  
  (:durative-action stir_sugar
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (banana_mashed)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sugar_added))))
  
  (:durative-action combine_dry
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (dry_combined))))
  
  (:durative-action combine_mixtures
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)) 
                    (at start (sugar_added)) 
                    (at start (dry_combined)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (mixture_combined))))
  
  (:durative-action scoop_cookies
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) 
                    (at start (oven_prepared)) 
                    (at start (mixture_combined)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (cookies_scooped))))
  
  (:durative-action bake_cookies
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) 
                    (at start (cookies_scooped)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (cookies_baked))))
)