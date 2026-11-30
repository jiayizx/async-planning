(define (problem shoulder_diagnosis_problem)
  (:domain shoulder_diagnosis)
  
  (:objects step1 step2 step3 step4 step5 step6 - step)
  
  (:init 
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (step_pending step4)
    (step_pending step5)
    (step_pending step6))
  
  (:goal (and 
    (step_done step1)
    (step_done step2)
    (step_done step3)
    (step_done step4)
    (step_done step5)
    (step_done step6)
    (assistant_requested)
    (slap_test_done)
    (impingement_test_done)
    (ac_joint_test_done)
    (bicep_test_done)
    (frozen_shoulder_test_done)))
)