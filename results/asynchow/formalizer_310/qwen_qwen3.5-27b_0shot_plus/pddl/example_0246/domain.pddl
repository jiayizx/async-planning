(define (domain puppy_homes)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?x - step)
    (step_done ?x - step)
    (requirements_established)
    (return_policy_established)
    (spay_clause_added)
    (owners_signed))
  
  (:durative-action establish_requirements
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (requirements_established))))
  
  (:durative-action establish_return_policy
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (return_policy_established))))
  
  (:durative-action add_spay_clause
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (spay_clause_added))))
  
  (:durative-action have_owners_sign
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s))
                    (at start (requirements_established))
                    (at start (return_policy_established))
                    (at start (spay_clause_added)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (owners_signed))))
)