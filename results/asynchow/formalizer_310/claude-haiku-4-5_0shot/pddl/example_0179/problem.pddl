(define (problem oily_skin_care_problem)
  (:domain oily_skin_care)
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
    (talk_to_professional_done)
    (try_face_masks_done)
    (use_blotting_pads_done)
    (consider_astringent_done)
  )
  )
)
