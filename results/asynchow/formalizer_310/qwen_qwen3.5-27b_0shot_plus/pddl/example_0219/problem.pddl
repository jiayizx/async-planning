(define (problem walk_in_swamp_problem)
  (:domain walk_in_swamp)
  
  (:objects step1 step2 step3 step4 step5 - step)
  
  (:init 
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (step_pending step4)
    (step_pending step5))
  
  (:goal (and 
    (step_done step1)
    (step_done step2)
    (step_done step3)
    (step_done step4)
    (step_done step5)
    (clothing_base_worn)
    (waterproof_covered)
    (gloves_worn)
    (feet_protected)
    (hat_worn)))
)