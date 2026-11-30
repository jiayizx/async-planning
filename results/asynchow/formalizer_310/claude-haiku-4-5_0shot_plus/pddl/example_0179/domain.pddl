(define (domain oily_skin_care)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (talk_to_professional_done)
    (try_face_masks_done)
    (use_blotting_pads_done)
    (consider_astringent_done)
    (care_complete)
  )
  (:durative-action talk_to_professional
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (talk_to_professional_done))
    )
  )
  (:durative-action try_face_masks
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and
      (at start (step_pending ?s))
      (at start (talk_to_professional_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (try_face_masks_done))
    )
  )
  (:durative-action use_blotting_pads
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (talk_to_professional_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (use_blotting_pads_done))
    )
  )
  (:durative-action consider_astringent
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (talk_to_professional_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (consider_astringent_done))
    )
  )
)
