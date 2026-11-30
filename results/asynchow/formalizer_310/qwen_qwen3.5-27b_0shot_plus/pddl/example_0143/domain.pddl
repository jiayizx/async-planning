(define (domain clean_silk_tie)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (spray_done)
    (wash_done)
    (tuck_done))
  
  (:durative-action spray_protector
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (wash_done)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (spray_done))))
  
  (:durative-action hand_wash
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (wash_done))))
  
  (:durative-action tuck_away
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (tuck_done))))
)