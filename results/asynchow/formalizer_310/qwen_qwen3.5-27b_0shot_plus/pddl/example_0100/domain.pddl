(define (domain save_for_vacation)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (budget_created)
    (work_more)
    (groceries_reduced)
    (alcohol_reduced)
    (eating_out_reduced)
    (vacation_saved))
  
  (:durative-action create_budget
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (budget_created))))
  
  (:durative-action work_more_hours
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s))
                    (at start (budget_created)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (work_more))))
  
  (:durative-action reduce_groceries
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s))
                    (at start (budget_created)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (groceries_reduced))))
  
  (:durative-action reduce_alcohol
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s))
                    (at start (budget_created)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (alcohol_reduced))))
  
  (:durative-action reduce_eating_out
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s))
                    (at start (budget_created)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (eating_out_reduced))
                 (at end (vacation_saved))))
)