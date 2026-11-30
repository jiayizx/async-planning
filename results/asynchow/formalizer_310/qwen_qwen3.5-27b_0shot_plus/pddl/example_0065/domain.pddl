(define (domain clothing_dressing)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (underwear_done)
    (pants_done)
    (shirt_done)
    (socks_done)
    (shoes_done)
  )
  
  (:durative-action put_on_underwear
    :parameters (?s - step)
    :duration (= ?duration 10)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (underwear_done)))
  )
  
  (:durative-action put_on_pants
    :parameters (?s - step)
    :duration (= ?duration 15)
    :condition (and (at start (step_pending ?s))
                    (at start (underwear_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (pants_done)))
  )
  
  (:durative-action put_on_shirt
    :parameters (?s - step)
    :duration (= ?duration 10)
    :condition (and (at start (step_pending ?s))
                    (at start (underwear_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (shirt_done)))
  )
  
  (:durative-action put_on_socks
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and (at start (step_pending ?s))
                    (at start (pants_done))
                    (at start (shirt_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (socks_done)))
  )
  
  (:durative-action put_on_shoes
    :parameters (?s - step)
    :duration (= ?duration 45)
    :condition (and (at start (step_pending ?s))
                    (at start (socks_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (shoes_done)))
  )
)