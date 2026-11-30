(define (problem raise_bike_handlebars_task)
  (:domain raise_bike_handlebars)
  
  (:objects
    step1 step2 step3 - step
  )
  
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
  )
  
  (:goal (and (step_done step1)
              (step_done step2)
              (step_done step3)
              (handlebars_positioned))
  )
)
