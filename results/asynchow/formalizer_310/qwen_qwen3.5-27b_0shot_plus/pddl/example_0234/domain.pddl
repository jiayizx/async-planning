(define (domain coworker_intervention)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (talked_to_coworkers)
    (discussed_with_supervisor)
    (stood_up_together))
  
  (:durative-action talk_to_coworkers
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (talked_to_coworkers))))
  
  (:durative-action discuss_with_supervisor
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (discussed_with_supervisor))))
  
  (:durative-action stand_up_together
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (talked_to_coworkers)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (stood_up_together))))
)