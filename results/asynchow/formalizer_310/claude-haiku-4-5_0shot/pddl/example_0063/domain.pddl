(define (domain breakfast)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (pan_on_stove_done)
    (ingredients_obtained_done)
    (butter_in_pan_done)
    (stove_on_done)
    (egg_added_done)
    (egg_cooked_done)
    (breakfast_served_done)
  )
  (:durative-action put_pan_on_stove
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (pan_on_stove_done))
    )
  )
  (:durative-action take_ingredients_from_fridge
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (ingredients_obtained_done))
    )
  )
  (:durative-action put_butter_in_pan
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and
      (at start (step_pending ?s))
      (at start (pan_on_stove_done))
      (at start (ingredients_obtained_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (butter_in_pan_done))
    )
  )
  (:durative-action turn_stove_on
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and
      (at start (step_pending ?s))
      (at start (butter_in_pan_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (stove_on_done))
    )
  )
  (:durative-action add_egg_to_pan
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and
      (at start (step_pending ?s))
      (at start (stove_on_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (egg_added_done))
    )
  )
  (:durative-action cook_egg
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (egg_added_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (egg_cooked_done))
    )
  )
  (:durative-action serve_and_enjoy
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and
      (at start (step_pending ?s))
      (at start (egg_cooked_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (breakfast_served_done))
    )
  )
)
