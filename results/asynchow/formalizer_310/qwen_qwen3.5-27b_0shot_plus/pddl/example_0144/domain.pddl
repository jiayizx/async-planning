(define (domain dispose_xray_film)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (cut_done)
    (donate_done)
    (crafts_done))
  
  (:durative-action cut_info
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (cut_done))))
  
  (:durative-action donate_films
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) (at start (cut_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (donate_done))))
  
  (:durative-action use_crafts
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)) (at start (cut_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (crafts_done))))
)