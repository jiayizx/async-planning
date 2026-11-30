(define (domain marshmallow-dessert)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (chocolate_melted)
    (kebabs_prepared)
    (dessert_complete)
  )
  
  (:durative-action melt_chocolate
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (chocolate_melted)))
  )
  
  (:durative-action prepare_kebabs
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (kebabs_prepared)))
  )
  
  (:durative-action drizzle_chocolate
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s))
                    (at start (chocolate_melted))
                    (at start (kebabs_prepared)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (dessert_complete)))
  )
)
