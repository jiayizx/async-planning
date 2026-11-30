(define (domain laundry)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (fabric_softener_bought)
    (detergent_bought)
    (clothes_gathered)
    (machine_opened)
    (clothes_loaded)
    (detergent_added)
    (machine_started))
  
  (:durative-action buy_fabric_softener
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (fabric_softener_bought))))
  
  (:durative-action buy_detergent
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (detergent_bought))))
  
  (:durative-action gather_clothes
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)) 
                    (at start (fabric_softener_bought)) 
                    (at start (detergent_bought)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (clothes_gathered))))
  
  (:durative-action open_machine
    :parameters (?s - step)
    :duration (= ?duration 20)
    :condition (and (at start (step_pending ?s)) 
                    (at start (clothes_gathered)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (machine_opened))))
  
  (:durative-action load_clothes
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)) 
                    (at start (machine_opened)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (clothes_loaded))))
  
  (:durative-action add_detergent
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and (at start (step_pending ?s)) 
                    (at start (machine_opened)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (detergent_added))))
  
  (:durative-action start_machine
    :parameters (?s - step)
    :duration (= ?duration 20)
    :condition (and (at start (step_pending ?s)) 
                    (at start (clothes_loaded)) 
                    (at start (detergent_added)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (machine_started)))))