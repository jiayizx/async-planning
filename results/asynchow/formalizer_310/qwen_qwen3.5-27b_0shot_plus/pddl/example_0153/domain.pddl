(define (domain boyfriend_move_in)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (relationship_discussed)
    (space_respected)
    (finances_discussed)
  )
  
  (:durative-action discuss_relationship
    :parameters ()
    :duration (= ?duration 7200)
    :condition (and (at start (step_pending step1)))
    :effect (and (at start (not (step_pending step1)))
                 (at end (step_done step1))
                 (at end (relationship_discussed)))
  )
  
  (:durative-action respect_space
    :parameters ()
    :duration (= ?duration 1209600)
    :condition (and (at start (step_pending step2)))
    :effect (and (at start (not (step_pending step2)))
                 (at end (step_done step2))
                 (at end (space_respected)))
  )
  
  (:durative-action discuss_finances
    :parameters ()
    :duration (= ?duration 7200)
    :condition (and (at start (step_pending step3))
                    (at start (relationship_discussed)))
    :effect (and (at start (not (step_pending step3)))
                 (at end (step_done step3))
                 (at end (finances_discussed)))
  )
)