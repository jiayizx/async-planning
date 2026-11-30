(define (domain snowman-building)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (decision_made)
    (gloves_on)
    (boots_on)
    (coat_on)
    (hat_on)
    (outside)
    (snowballs_rolling)
  )
  
  (:durative-action decide_to_build
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (decision_made)))
  )
  
  (:durative-action put_on_gloves
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and (at start (step_pending ?s)) (at start (decision_made)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (gloves_on)))
  )
  
  (:durative-action put_on_boots
    :parameters (?s - step)
    :duration (= ?duration 180)
    :condition (and (at start (step_pending ?s)) (at start (decision_made)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (boots_on)))
  )
  
  (:durative-action put_on_coat
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)) (at start (decision_made)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (coat_on)))
  )
  
  (:durative-action put_on_hat
    :parameters (?s - step)
    :duration (= ?duration 10)
    :condition (and (at start (step_pending ?s)) (at start (decision_made)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (hat_on)))
  )
  
  (:durative-action walk_outside
    :parameters (?s - step)
    :duration (= ?duration 20)
    :condition (and (at start (step_pending ?s)) (at start (gloves_on)) (at start (boots_on)) (at start (coat_on)) (at start (hat_on)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (outside)))
  )
  
  (:durative-action roll_snow_into_balls
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and (at start (step_pending ?s)) (at start (outside)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (snowballs_rolling)))
  )
)
