(define (domain italian_greyhound_den)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (materials_found)
    (pillow_case_made)
    (jacket_cut)
    (case_and_jacket_sewn)
    (pet_acclimated)
  )
  (:durative-action find_materials
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (materials_found))
    )
  )
  (:durative-action make_pillow_case
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and
      (at start (step_pending ?s))
      (at start (materials_found))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (pillow_case_made))
    )
  )
  (:durative-action cut_jacket
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and
      (at start (step_pending ?s))
      (at start (materials_found))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (jacket_cut))
    )
  )
  (:durative-action sew_case_and_jacket
    :parameters (?s - step)
    :duration (= ?duration 2700)
    :condition (and
      (at start (step_pending ?s))
      (at start (pillow_case_made))
      (at start (jacket_cut))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (case_and_jacket_sewn))
    )
  )
  (:durative-action acclimate_pet
    :parameters (?s - step)
    :duration (= ?duration 1209600)
    :condition (and
      (at start (step_pending ?s))
      (at start (case_and_jacket_sewn))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (pet_acclimated))
    )
  )
)
