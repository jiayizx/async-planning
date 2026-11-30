(define (domain shoulder_diagnosis)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (assistant_requested)
    (slap_test_done)
    (impingement_test_done)
    (ac_joint_test_done)
    (bicep_test_done)
    (frozen_shoulder_test_done))
  
  (:durative-action ask_assistant
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (assistant_requested))))
  
  (:durative-action perform_slap_test
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)) (at start (assistant_requested)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (slap_test_done))))
  
  (:durative-action perform_impingement_test
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (assistant_requested)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (impingement_test_done))))
  
  (:durative-action perform_ac_joint_test
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (assistant_requested)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (ac_joint_test_done))))
  
  (:durative-action perform_bicep_test
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (assistant_requested)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (bicep_test_done))))
  
  (:durative-action perform_frozen_shoulder_test
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)) (at start (assistant_requested)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (frozen_shoulder_test_done))))
)