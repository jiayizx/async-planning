(define (domain caramelized_toast)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (margarine_scooped)
    (ingredients_mashed)
    (mixture_spread)
    (bread_toasted)
    (toast_enjoyed))
  
  (:durative-action scoop_margarine
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (margarine_scooped))))
  
  (:durative-action mash_ingredients
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and (at start (step_pending ?s)) (at start (margarine_scooped)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (ingredients_mashed))))
  
  (:durative-action spread_mixture
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)) 
                    (at start (ingredients_mashed))
                    (at start (bread_toasted)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (mixture_spread))))
  
  (:durative-action toast_bread
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (bread_toasted))))
  
  (:durative-action enjoy_toast
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (mixture_spread)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (toast_enjoyed))))
)