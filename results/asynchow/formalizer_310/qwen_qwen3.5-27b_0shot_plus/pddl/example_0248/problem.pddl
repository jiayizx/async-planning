(define (problem make_guessing_box)
  (:domain guessing_box)
  
  (:objects step1 step2 step3 - step)
  
  (:init 
    (step_pending step1)
    (step_pending step2)
    (step_pending step3))
  
  (:goal (and (step_done step1) (step_done step2) (step_done step3) (rectangle_cut) (circle_cut)))
)