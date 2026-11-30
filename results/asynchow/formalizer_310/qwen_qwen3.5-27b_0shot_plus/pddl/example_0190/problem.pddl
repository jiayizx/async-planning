(define (problem evolve_munchlax)
  (:domain pokemon_evolution)
  
  (:objects
    step1 step2 step3 step4 - step
  )
  
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (step_pending step4)
    (not (step_done step1))
    (not (step_done step2))
    (not (step_done step3))
    (not (step_done step4))
    (not (step2_done))
    (not (step1_done))
    (not (step3_done))
    (not (step4_done))
    (not (evolution_complete))
  )
  
  (:goal (and
    (step_done step1)
    (step_done step2)
    (step_done step3)
    (step_done step4)
    (step3_done)
    (step4_done)
  ))
)
