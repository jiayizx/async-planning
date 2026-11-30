(define (problem overcome_fear_reading_problem)
  (:domain overcome_fear_reading)
  
  (:objects step1 step2 step3 - step)
  
  (:init 
    (step_pending step1)
    (step_pending step2)
    (step_pending step3))
  
  (:goal (and (step_done step1) 
              (step_done step2) 
              (step_done step3)
              (step3_done)))
)