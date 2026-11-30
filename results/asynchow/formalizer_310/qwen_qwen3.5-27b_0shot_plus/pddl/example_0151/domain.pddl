(define (domain buy_firearms_brazil)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (documents_prepared_1)
    (documents_prepared_2)
    (application_filled)
  )
  
  (:durative-action fill_application
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s))
                    (at start (documents_prepared_1))
                    (at start (documents_prepared_2)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (application_filled)))
  )
  
  (:durative-action prepare_documents_1
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (documents_prepared_1)))
  )
  
  (:durative-action prepare_documents_2
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (documents_prepared_2)))
  )
)