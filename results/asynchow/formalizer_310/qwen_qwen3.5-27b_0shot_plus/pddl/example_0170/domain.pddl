(define (domain minimalist_living)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (discussed_with_loved_ones)
    (considered_smaller_space)
    (thought_car_less)
    (cleared_furniture))
  
  (:durative-action discuss_changes
    :parameters (?s - step)
    :duration (= ?duration 1209600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (discussed_with_loved_ones))))
  
  (:durative-action consider_moving
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s)) 
                    (at start (discussed_with_loved_ones)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (considered_smaller_space))))
  
  (:durative-action think_car_less
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s)) 
                    (at start (discussed_with_loved_ones)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (thought_car_less))))
  
  (:durative-action clear_furniture
    :parameters (?s - step)
    :duration (= ?duration 172800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (considered_smaller_space)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (cleared_furniture))))
)