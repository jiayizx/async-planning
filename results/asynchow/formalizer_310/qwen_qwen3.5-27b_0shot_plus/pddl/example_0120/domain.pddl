(define (domain snack_domain)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (walk_into_kitchen)
    (cupboard_opened)
    (items_reviewed)
    (food_decided)
    (food_reached))
  
  (:durative-action walk_into_kitchen_action
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (walk_into_kitchen))))
  
  (:durative-action open_cupboard_action
    :parameters (?s - step)
    :duration (= ?duration 10)
    :condition (and (at start (step_pending ?s))
                    (at start (walk_into_kitchen)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (cupboard_opened))))
  
  (:durative-action look_through_items_action
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s))
                    (at start (cupboard_opened)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (items_reviewed))))
  
  (:durative-action decide_food_action
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s))
                    (at start (cupboard_opened)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (food_decided))))
  
  (:durative-action reach_food_action
    :parameters (?s - step)
    :duration (= ?duration 1)
    :condition (and (at start (step_pending ?s))
                    (at start (items_reviewed))
                    (at start (food_decided)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (food_reached))))
)