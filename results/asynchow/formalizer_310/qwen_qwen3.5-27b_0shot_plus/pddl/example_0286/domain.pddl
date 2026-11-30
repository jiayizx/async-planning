(define (domain poetry_book_creation)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (collection_assembled)
    (manuscript_ready)
    (publishing_route_found)
    (materials_sent)
    (book_created)
  )
  
  (:durative-action prepare_manuscript
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s)) (at start (collection_assembled)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (manuscript_ready)))
  )
  
  (:durative-action find_publishing_route
    :parameters (?s - step)
    :duration (= ?duration 1209600)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (publishing_route_found)))
  )
  
  (:durative-action assemble_collection
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (collection_assembled)))
  )
  
  (:durative-action send_materials
    :parameters (?s - step)
    :duration (= ?duration 1209600)
    :condition (and (at start (step_pending ?s)) (at start (manuscript_ready)) (at start (publishing_route_found)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (materials_sent)) (at end (book_created)))
  )
)
