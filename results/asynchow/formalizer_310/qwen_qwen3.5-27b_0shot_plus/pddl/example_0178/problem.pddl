(define (problem create_prison_tattoo_ink)
  (:domain prison_tattoo_ink)
  
  (:objects step1 step2 step3 - step)
  
  (:init 
    (step_pending step1)
    (step_pending step2)
    (step_pending step3))
  
  (:goal (and (step_done step1) 
              (step_done step2) 
              (step_done step3) 
              (ink_mixed)))
)