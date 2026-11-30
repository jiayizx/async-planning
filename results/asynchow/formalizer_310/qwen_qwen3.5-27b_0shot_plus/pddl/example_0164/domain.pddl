(define (domain art_supplies)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (sketch_done)
    (hold_marker_done)
    (color_done))

  (:durative-action sketch_picture
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (hold_marker_done)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (sketch_done))))

  (:durative-action hold_marker
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (hold_marker_done))))

  (:durative-action color_direction
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)) (at start (hold_marker_done)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (color_done))))
)