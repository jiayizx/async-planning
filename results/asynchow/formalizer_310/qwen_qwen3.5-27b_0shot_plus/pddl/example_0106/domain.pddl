(define (domain muscle_development)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (find_gym_done)
    (find_trainer_done)
    (eat_protein_done)
    (increase_exercise_done)
    (work_out_done)
  )
  
  (:durative-action find_gym
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (find_gym_done)))
  )
  
  (:durative-action find_trainer
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s))
                    (at start (find_gym_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (find_trainer_done)))
  )
  
  (:durative-action eat_protein
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s))
                    (at start (find_trainer_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (eat_protein_done)))
  )
  
  (:durative-action increase_exercise
    :parameters (?s - step)
    :duration (= ?duration 2592000)
    :condition (and (at start (step_pending ?s))
                    (at start (eat_protein_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (increase_exercise_done)))
  )
  
  (:durative-action work_out
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s))
                    (at start (eat_protein_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (work_out_done)))
  )
)
