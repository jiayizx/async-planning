(define (problem download_psp_games)
  (:domain psp_games)
  
  (:objects step1 step2 step3 - step)
  
  (:init (step_pending step1)
         (step_pending step2)
         (step_pending step3))
  
  (:goal (and (step_done step1)
              (step_done step2)
              (step_done step3)
              (memory_purchased)
              (memory_formatted)
              (firmware_checked)))
)