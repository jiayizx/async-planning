(define (domain androgen_treatment)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (test_confirmed)
    (birth_control_discussed)
    (hypoglycemic_medication_obtained)
    (anti_androgen_discussed)
  )
  
  (:durative-action get_tested
    :parameters (?s - step)
    :duration (= ?duration 1209600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (test_confirmed)))
  )
  
  (:durative-action discuss_birth_control
    :parameters (?s - step)
    :duration (= ?duration 7257600)
    :condition (and (at start (step_pending ?s))
                    (at start (test_confirmed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (birth_control_discussed)))
  )
  
  (:durative-action get_hypoglycemic_medication
    :parameters (?s - step)
    :duration (= ?duration 14515200)
    :condition (and (at start (step_pending ?s))
                    (at start (test_confirmed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (hypoglycemic_medication_obtained)))
  )
  
  (:durative-action discuss_anti_androgen
    :parameters (?s - step)
    :duration (= ?duration 14515200)
    :condition (and (at start (step_pending ?s))
                    (at start (test_confirmed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (anti_androgen_discussed)))
  )
)
