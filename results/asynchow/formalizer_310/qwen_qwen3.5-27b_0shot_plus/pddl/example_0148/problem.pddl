(define (problem charge_bmw_key)
  (:domain bmw_key_charging)
  
  (:objects step1 step2 step3 - step)
  
  (:init 
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (not (step_done step1))
    (not (step_done step2))
    (not (step_done step3))
    (not (wireless_charging_inserted))
    (not (led_light_verified))
    (not (wired_charging_connected)))
  
  (:goal (and (step_done step1) 
              (step_done step2) 
              (step_done step3) 
              (led_light_verified)))
)