(define (domain work_advancement)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (decided)
    (early_late)
    (monitored)
    (productivity_shown)
    (goal_reached))
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (decided))))
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 2592000)
    :condition (and (at start (step_pending ?s)) (at start (decided)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (early_late))))
  
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 864000)
    :condition (and (at start (step_pending ?s)) (at start (decided)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (monitored))))
  
  (:durative-action do_step4
    :parameters (?s - step)
    :duration (= ?duration 2592000)
    :condition (and (at start (step_pending ?s)) (at start (early_late)) (at start (monitored)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (productivity_shown))))
  
  (:durative-action do_step5
    :parameters (?s - step)
    :duration (= ?duration 2592000)
    :condition (and (at start (step_pending ?s)) (at start (productivity_shown)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (goal_reached))))
)