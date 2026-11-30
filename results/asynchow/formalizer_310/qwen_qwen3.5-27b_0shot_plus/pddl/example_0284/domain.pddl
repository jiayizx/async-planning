(define (domain sumac_usage)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (sumac_purchased)
    (sumac_used_in_dish)
    (sumac_added_to_dips)
    (sumac_used_in_marinade)
    (sumac_added_to_zaatar)
    (sumac_added_to_frittata)
    (sumac_sprinkled_on_vegetables))
  
  (:durative-action purchase_sumac
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sumac_purchased))))
  
  (:durative-action use_in_dish
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (sumac_purchased)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sumac_used_in_dish))))
  
  (:durative-action add_to_dips
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and (at start (step_pending ?s)) (at start (sumac_purchased)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sumac_added_to_dips))))
  
  (:durative-action use_in_marinade
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)) (at start (sumac_purchased)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sumac_used_in_marinade))))
  
  (:durative-action add_to_zaatar
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and (at start (step_pending ?s)) (at start (sumac_purchased)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sumac_added_to_zaatar))))
  
  (:durative-action add_to_frittata
    :parameters (?s - step)
    :duration (= ?duration 480)
    :condition (and (at start (step_pending ?s)) (at start (sumac_purchased)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sumac_added_to_frittata))))
  
  (:durative-action sprinkle_on_vegetables
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and (at start (step_pending ?s)) (at start (sumac_purchased)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sumac_sprinkled_on_vegetables))))
)