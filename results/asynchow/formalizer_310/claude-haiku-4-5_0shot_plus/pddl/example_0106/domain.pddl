(define (domain muscle_development)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (gym_found)
    (trainer_found)
    (protein_eaten)
    (exercise_increased)
    (workout_daily)
    (muscles_developed)
  )
  (:durative-action find_gym
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (gym_found))
    )
  )
  (:durative-action find_trainer
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and
      (at start (step_pending ?s))
      (at start (gym_found))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (trainer_found))
    )
  )
  (:durative-action eat_protein
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and
      (at start (step_pending ?s))
      (at start (trainer_found))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (protein_eaten))
    )
  )
  (:durative-action increase_exercise
    :parameters (?s - step)
    :duration (= ?duration 2592000)
    :condition (and
      (at start (step_pending ?s))
      (at start (protein_eaten))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (exercise_increased))
    )
  )
  (:durative-action workout_everyday
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and
      (at start (step_pending ?s))
      (at start (protein_eaten))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (workout_daily))
      (at end (muscles_developed))
    )
  )
)
