(define (domain cook-sea-urchin)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (fishmonger_located)
    (urchin_opened)
    (tongues_scooped)
    (grill_prepared)
    (urchin_served)
  )
  (:durative-action locate_fishmonger
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (fishmonger_located))
    )
  )
  (:durative-action cut_urchin_opening
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (fishmonger_located))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (urchin_opened))
    )
  )
  (:durative-action scoop_tongues
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (urchin_opened))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (tongues_scooped))
    )
  )
  (:durative-action prepare_grill
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (grill_prepared))
    )
  )
  (:durative-action serve_urchin
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (tongues_scooped))
      (at start (grill_prepared))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (urchin_served))
    )
  )
)
