(define (domain maple_finish)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (stir_done)
    (paint_done)
    (dry_done)
    (sand_done)
    (second_coat_done)
    (maple_finished))
  
  (:durative-action stir_polyurethane
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (stir_done))))
  
  (:durative-action paint_first_coat
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)) 
                    (at start (stir_done))
                    (at start (second_coat_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (paint_done))))
  
  (:durative-action let_dry
    :parameters (?s - step)
    :duration (= ?duration 14400)
    :condition (and (at start (step_pending ?s)) 
                    (at start (paint_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (dry_done))
                 (at end (maple_finished))))
  
  (:durative-action sand_finish
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sand_done))))
  
  (:durative-action apply_second_coat
    :parameters (?s - step)
    :duration (= ?duration 14400)
    :condition (and (at start (step_pending ?s)) 
                    (at start (sand_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (second_coat_done))))
)
