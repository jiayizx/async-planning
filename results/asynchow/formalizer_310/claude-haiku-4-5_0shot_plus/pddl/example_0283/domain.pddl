(define (domain shrimp_tempura_roll)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (shrimp_prepared)
    (egg_water_combined)
    (flour_added_to_batter)
    (shrimp_coated_in_flour)
    (shrimp_dipped_in_batter)
    (oil_heated)
    (shrimp_fried)
  )

  (:durative-action prepare_shrimp
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (shrimp_prepared))
    )
  )

  (:durative-action combine_egg_water
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (egg_water_combined))
    )
  )

  (:durative-action add_flour_to_batter
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and
      (at start (step_pending ?s))
      (at start (egg_water_combined))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (flour_added_to_batter))
    )
  )

  (:durative-action coat_shrimp_in_flour
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (shrimp_prepared))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (shrimp_coated_in_flour))
    )
  )

  (:durative-action dip_shrimp_in_batter
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and
      (at start (step_pending ?s))
      (at start (flour_added_to_batter))
      (at start (shrimp_coated_in_flour))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (shrimp_dipped_in_batter))
    )
  )

  (:durative-action heat_oil
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (oil_heated))
    )
  )

  (:durative-action fry_shrimp
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (shrimp_dipped_in_batter))
      (at start (oil_heated))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (shrimp_fried))
    )
  )
)
