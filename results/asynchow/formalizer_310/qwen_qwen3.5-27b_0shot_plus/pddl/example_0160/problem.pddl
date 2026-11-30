(define (problem flight_bump_reaction_problem)
  (:domain flight_bump_reaction)
  
  (:objects
    step1 step2 step3 step4 - step
  )
  
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (step_pending step4)
  )
  
  (:goal (and
    (step_done step1)
    (step_done step2)
    (step_done step3)
    (step_done step4)
    (gate_agent_spoken)
    (flight_confirmed)
    (reimbursement_asked)
    (vouchers_asked)
  ))
)
