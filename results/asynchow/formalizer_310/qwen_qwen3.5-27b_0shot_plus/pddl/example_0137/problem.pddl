(define (problem identify_hornet_problem)
  (:domain identify_hornet)
  
  (:init 
    (step_pending_step1)
    (step_pending_step2)
    (step_pending_step3))
  
  (:goal (and (step_done_step1) (step_done_step2) (step_done_step3) (hornet_identified)))
)