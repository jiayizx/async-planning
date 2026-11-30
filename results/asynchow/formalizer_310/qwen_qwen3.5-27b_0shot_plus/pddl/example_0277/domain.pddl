(define (domain raise_bike_handlebars)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (handlebars_raised)
    (handlebars_lowered)
    (handlebars_positioned)
  )
  
  (:durative-action raise_handlebars_casual
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (handlebars_raised)))
  )
  
  (:durative-action lower_handlebars_aero
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (handlebars_lowered)))
  )
  
  (:durative-action position_handlebars_comfort
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s))
                    (at start (handlebars_raised))
                    (at start (handlebars_lowered)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (handlebars_positioned)))
  )
)
