(define (domain go-to-movies)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (shower_dressed)
    (movie_found)
    (tickets_bought)
    (tickets_printed)
    (house_locked)
    (at_theatre)
    (entered_theatre)
  )
  
  (:durative-action do_shower_and_dress
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (shower_dressed)))
  )
  
  (:durative-action do_find_movie
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (movie_found)))
  )
  
  (:durative-action do_buy_tickets
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)) (at start (movie_found)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (tickets_bought)))
  )
  
  (:durative-action do_print_tickets
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)) (at start (tickets_bought)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (tickets_printed)))
  )
  
  (:durative-action do_leave_and_lock
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (shower_dressed)) (at start (tickets_printed)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (house_locked)))
  )
  
  (:durative-action do_go_to_theatre
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and (at start (step_pending ?s)) (at start (house_locked)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (at_theatre)))
  )
  
  (:durative-action do_present_tickets
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)) (at start (at_theatre)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (entered_theatre)))
  )
)
