(define (domain piano_buying)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (visit_stores_done)
    (decide_piano_done)
    (pay_delivery_done)
    (piano_arrives_done)
    (try_options_done))
  
  (:durative-action visit_stores
    :parameters (?s - step)
    :duration (= ?duration 259200)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (visit_stores_done))))
  
  (:durative-action decide_piano
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) 
                    (at start (visit_stores_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (decide_piano_done))))
  
  (:durative-action try_options
    :parameters (?s - step)
    :duration (= ?duration 172800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (visit_stores_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (try_options_done))))
  
  (:durative-action pay_delivery
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) 
                    (at start (decide_piano_done)) 
                    (at start (try_options_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (pay_delivery_done))))
  
  (:durative-action piano_arrives
    :parameters (?s - step)
    :duration (= ?duration 172800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (pay_delivery_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (piano_arrives_done))))
)