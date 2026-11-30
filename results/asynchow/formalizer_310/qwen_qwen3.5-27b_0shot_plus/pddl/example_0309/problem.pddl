(define (problem read_palms_problem)
  (:domain read_palms)
  
  (:objects
    step1 step2 step3 step4 step5 step6 step7 step8 step9 - step)
  
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (step_pending step4)
    (step_pending step5)
    (step_pending step6)
    (step_pending step7)
    (step_pending step8)
    (step_pending step9))
  
  (:goal (and
    (step_done step1)
    (step_done step2)
    (step_done step3)
    (step_done step4)
    (step_done step5)
    (step_done step6)
    (step_done step7)
    (step_done step8)
    (step_done step9)
    (heart_interpreted)
    (head_examined)
    (life_evaluated)
    (fate_studied)))
)
