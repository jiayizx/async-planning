(define (domain reference_numeric_style)
  (:requirements :durative-actions)
  
  (:predicates 
    (step_pending ?s)
    (step_done ?s)
    (version_confirmed)
    (citations_numbered_individually)
    (citations_numbered_alphabetically))
  
  (:durative-action ask_version
    :parameters (?s)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (version_confirmed))))
  
  (:durative-action number_individually
    :parameters (?s)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s))
                    (at start (version_confirmed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (citations_numbered_individually))))
  
  (:durative-action number_alphabetically
    :parameters (?s)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s))
                    (at start (version_confirmed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (citations_numbered_alphabetically))))
)
