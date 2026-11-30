(define (domain pasta_preparation)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (pasta_cooked)
    (olive_oil_garlic_parmesan_done)
    (tomato_sauce_done)
    (salad_done)
  )
  (:durative-action cook_pasta
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (pasta_cooked))
    )
  )
  (:durative-action add_olive_oil_garlic_parmesan
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and
      (at start (step_pending ?s))
      (at start (pasta_cooked))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (olive_oil_garlic_parmesan_done))
    )
  )
  (:durative-action add_tomato_sauce
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and
      (at start (step_pending ?s))
      (at start (pasta_cooked))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (tomato_sauce_done))
    )
  )
  (:durative-action make_salad
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and
      (at start (step_pending ?s))
      (at start (pasta_cooked))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (salad_done))
    )
  )
)
