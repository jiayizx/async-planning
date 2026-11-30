(define (domain snack-domain)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (kitchen_entered)
    (cupboard_opened)
    (items_reviewed)
    (food_decided)
    (food_reached)
  )
  (:durative-action walk_to_kitchen
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (kitchen_entered))
    )
  )
  (:durative-action open_cupboard
    :parameters (?s - step)
    :duration (= ?duration 10)
    :condition (and
      (at start (step_pending ?s))
      (at start (kitchen_entered))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (cupboard_opened))
    )
  )
  (:durative-action look_through_cupboard
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (cupboard_opened))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (items_reviewed))
    )
  )
  (:durative-action decide_food
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (cupboard_opened))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (food_decided))
    )
  )
  (:durative-action reach_for_food
    :parameters (?s - step)
    :duration (= ?duration 1)
    :condition (and
      (at start (step_pending ?s))
      (at start (items_reviewed))
      (at start (food_decided))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (food_reached))
    )
  )
)
