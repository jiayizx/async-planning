(define (domain diet_planning)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (recommendations_obtained)
    (research_completed)
    (comparison_completed)
    (doctor_consulted)
    (commitment_made)
  )
  
  (:durative-action get_recommendations
    :parameters (?s - step)
    :duration (= ?duration 10800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (recommendations_obtained)))
  )
  
  (:durative-action look_up_diets
    :parameters (?s - step)
    :duration (= ?duration 18000)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (research_completed)))
  )
  
  (:durative-action make_commitment
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and (at start (step_pending ?s))
                    (at start (recommendations_obtained))
                    (at start (research_completed))
                    (at start (comparison_completed))
                    (at start (doctor_consulted)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (commitment_made)))
  )
  
  (:durative-action compare_diets
    :parameters (?s - step)
    :duration (= ?duration 10800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (comparison_completed)))
  )
  
  (:durative-action talk_to_doctor
    :parameters (?s - step)
    :duration (= ?duration 10800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (doctor_consulted)))
  )
)