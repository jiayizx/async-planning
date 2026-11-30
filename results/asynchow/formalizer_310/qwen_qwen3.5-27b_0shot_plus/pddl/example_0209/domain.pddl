(define (domain kidney_donor)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (hospital_recovery_complete)
    (pain_management_complete)
    (followup_preparation_complete))
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s))
                 (at end (hospital_recovery_complete))))
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 1209600)
    :condition (and (at start (step_pending ?s))
                    (at start (hospital_recovery_complete)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (pain_management_complete))))
  
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 4838400)
    :condition (and (at start (step_pending ?s))
                    (at start (hospital_recovery_complete)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (followup_preparation_complete))))
)
