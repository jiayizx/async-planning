(define (domain pool_fun)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s)
    (step_done ?s)
    (toys_bought)
    (diving_enjoyed)
    (camera_bought))
  
  (:durative-action enjoy_diving_step1
    :duration (and (>= ?duration 1800) (<= ?duration 1800))
    :condition (and (at start (step_pending step1)) (at start (toys_bought)))
    :effect (and (at start (not (step_pending step1))) (at end (step_done step1)) (at end (diving_enjoyed))))
  
  (:durative-action buy_camera_step2
    :duration (and (>= ?duration 3600) (<= ?duration 3600))
    :condition (at start (step_pending step2))
    :effect (and (at start (not (step_pending step2))) (at end (step_done step2)) (at end (camera_bought))))
  
  (:durative-action buy_toys_step3
    :duration (and (>= ?duration 1200) (<= ?duration 1200))
    :condition (at start (step_pending step3))
    :effect (and (at start (not (step_pending step3))) (at end (step_done step3)) (at end (toys_bought))))
)