(define (domain freeze_watermelon)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (sugar_boiled)
    (syrup_chilled)
    (watermelon_combined)
    (wax_paper_covered)
    (fruit_frozen)
  )
  (:durative-action boil_sugar_water
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (sugar_boiled))
    )
  )
  (:durative-action chill_syrup
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (sugar_boiled))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (syrup_chilled))
    )
  )
  (:durative-action combine_watermelon_syrup
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (syrup_chilled))
      (at start (wax_paper_covered))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (watermelon_combined))
    )
  )
  (:durative-action cover_with_wax_paper
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (wax_paper_covered))
    )
  )
  (:durative-action freeze_fruit
    :parameters (?s - step)
    :duration (= ?duration 31536000)
    :condition (and
      (at start (step_pending ?s))
      (at start (watermelon_combined))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (fruit_frozen))
    )
  )
)
