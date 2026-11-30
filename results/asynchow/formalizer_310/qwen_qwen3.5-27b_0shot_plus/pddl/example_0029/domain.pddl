(define (domain leave_house)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (decide_where_to_go_done)
    (clothing_on_done)
    (keys_wallet_found_done)
    (mirror_checked_done)
    (shoes_on_done)
    (stepped_outside_done))
  
  (:durative-action decide_where_to_go
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (decide_where_to_go_done))))
  
  (:durative-action put_clothing_on
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s))
                    (at start (decide_where_to_go_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (clothing_on_done))))
  
  (:durative-action find_keys_wallet
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and (at start (step_pending ?s))
                    (at start (decide_where_to_go_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (keys_wallet_found_done))))
  
  (:durative-action check_mirror
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s))
                    (at start (clothing_on_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (mirror_checked_done))))
  
  (:durative-action put_on_shoes
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s))
                    (at start (clothing_on_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (shoes_on_done))))
  
  (:durative-action step_outside
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s))
                    (at start (keys_wallet_found_done))
                    (at start (mirror_checked_done))
                    (at start (shoes_on_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (stepped_outside_done))))
)