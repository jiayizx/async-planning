(define (domain yellowstone-trip)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (attractions_looked_up)
    (map_looked_up)
    (driven_to_yellowstone)
    (at_park_entrance)
    (attractions_visited)
  )
  (:durative-action look_up_attractions
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (attractions_looked_up))
    )
  )
  (:durative-action look_up_map
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (map_looked_up))
    )
  )
  (:durative-action drive_to_yellowstone
    :parameters (?s - step)
    :duration (= ?duration 21600)
    :condition (and
      (at start (step_pending ?s))
      (at start (attractions_looked_up))
      (at start (map_looked_up))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (driven_to_yellowstone))
    )
  )
  (:durative-action go_to_park_entrance
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (driven_to_yellowstone))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (at_park_entrance))
    )
  )
  (:durative-action visit_attractions
    :parameters (?s - step)
    :duration (= ?duration 18000)
    :condition (and
      (at start (step_pending ?s))
      (at start (at_park_entrance))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (attractions_visited))
    )
  )
)
