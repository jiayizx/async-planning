(define (domain conjugate_puedo)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (phrases_learned)
    (yo_puedo_said)
    (tu_puedes_used)
    (third_person_chosen)
    (emos_added)
    (ustedes_pueden_used)
    (ellos_ellas_pueden_chosen))
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (phrases_learned)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (yo_puedo_said))))
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (phrases_learned)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (tu_puedes_used))))
  
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (phrases_learned)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (third_person_chosen))))
  
  (:durative-action do_step4
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (phrases_learned)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (emos_added))))
  
  (:durative-action do_step5
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (phrases_learned)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (ustedes_pueden_used))))
  
  (:durative-action do_step6
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (phrases_learned)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (ellos_ellas_pueden_chosen))))
  
  (:durative-action do_step7
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (phrases_learned))))
)