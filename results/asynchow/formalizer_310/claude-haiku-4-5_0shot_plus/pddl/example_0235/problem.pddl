(define (problem attract-birds-problem)
  (:domain attract-birds)
  (:objects
    step1 step2 step3 - step
  )
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
  )
  (:goal (and
    (step_done step1)
    (step_done step2)
    (step_done step3)
    (hang_nest_box_done)
    (install_nest_box_done)
    (provide_nesting_materials_done)
  )
  )
)
