(define (domain get_books)
  (:requirements :durative-actions)
  
  (:predicates 
    (step_pending ?s)
    (step_done ?s)
    (shower_done)
    (clothes_done)
    (shoes_done)
    (drive_done)
    (books_found))
  
  (:durative-action take_shower
    :parameters (?s)
    :duration (= ?duration 1200)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (shower_done))))
  
  (:durative-action put_on_clothes
    :parameters (?s)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (shower_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (clothes_done))))
  
  (:durative-action put_on_shoes
    :parameters (?s)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)) (at start (shower_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (shoes_done))))
  
  (:durative-action drive_to_bookstore
    :parameters (?s)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)) (at start (clothes_done)) (at start (shoes_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (drive_done))))
  
  (:durative-action find_books
    :parameters (?s)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (shoes_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (books_found))))
)