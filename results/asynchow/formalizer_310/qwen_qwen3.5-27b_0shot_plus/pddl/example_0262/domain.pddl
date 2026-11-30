(define (domain braided_double_buns)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (ponytails_created)
    (braids_twisted)
    (right_bun_wrapped)
    (left_bun_wrapped)
    (bun_secured)
    (task_finished))
  
  (:durative-action pull_hair_up
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (ponytails_created))))
  
  (:durative-action twist_braids
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)) 
                    (at start (ponytails_created)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (braids_twisted))))
  
  (:durative-action wrap_right_bun
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and (at start (step_pending ?s)) 
                    (at start (braids_twisted)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (right_bun_wrapped))))
  
  (:durative-action wrap_left_bun
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and (at start (step_pending ?s)) 
                    (at start (braids_twisted)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (left_bun_wrapped))))
  
  (:durative-action secure_bun
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)) 
                    (at start (right_bun_wrapped)) 
                    (at start (left_bun_wrapped)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (bun_secured))))
  
  (:durative-action finish_task
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)) 
                    (at start (bun_secured)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (task_finished))))
)
