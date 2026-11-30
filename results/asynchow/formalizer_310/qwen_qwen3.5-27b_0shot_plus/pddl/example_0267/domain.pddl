(define (domain ear_reflexology_chart)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (emotional_points_identified)
    (sympathy_guilt_selfpity_identified)
    (depression_overwhelmed_located)
    (anger_fear_expression_found)
    (love_openness_centered)
  )
  
  (:durative-action learn_emotional_points
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (emotional_points_identified)))
  )
  
  (:durative-action identify_sympathy_guilt_selfpity
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s))
                    (at start (emotional_points_identified)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (sympathy_guilt_selfpity_identified)))
  )
  
  (:durative-action locate_depression_overwhelmed
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s))
                    (at start (emotional_points_identified)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (depression_overwhelmed_located)))
  )
  
  (:durative-action find_anger_fear_expression
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s))
                    (at start (emotional_points_identified)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (anger_fear_expression_found)))
  )
  
  (:durative-action find_love_openness_center
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s))
                    (at start (emotional_points_identified)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (love_openness_centered)))
  )
)
