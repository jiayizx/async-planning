(define (domain dishwasher_repair)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (pump_purchased)
    (power_cut)
    (dishwasher_removed)
    (wires_disconnected)
    (old_pump_disconnected)
    (new_pump_installed)
    (dishwasher_reconnected))
  
  (:durative-action purchase_pump
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (pump_purchased))))
  
  (:durative-action cut_power_water
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (power_cut))))
  
  (:durative-action remove_dishwasher
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s))
                    (at start (power_cut)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (dishwasher_removed))))
  
  (:durative-action disconnect_wires
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s))
                    (at start (dishwasher_removed)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (wires_disconnected))))
  
  (:durative-action disconnect_old_pump
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s))
                    (at start (wires_disconnected)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (old_pump_disconnected))))
  
  (:durative-action install_new_pump
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s))
                    (at start (pump_purchased))
                    (at start (old_pump_disconnected)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (new_pump_installed))))
  
  (:durative-action reconnect_dishwasher
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s))
                    (at start (new_pump_installed)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (dishwasher_reconnected))))
)