(define (domain blackhead_treatment)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (step1_complete)
    (step2_complete)
    (step3_complete))
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (at start (step_pending ?s))
    :effect (and 
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (step1_complete))))
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and 
      (at start (step_pending ?s))
      (at start (step1_complete)))
    :effect (and 
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (step2_complete))))
  
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and 
      (at start (step_pending ?s))
      (at start (step1_complete)))
    :effect (and 
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (step3_complete))))
)