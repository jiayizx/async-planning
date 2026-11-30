(define (domain labradoodle_grooming)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (bathe_done)
    (tub_ready)
    (shampoo_applied)
    (shampoo_rinsed)
    (dried_off)
  )
  
  (:durative-action do_bathe
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (bathe_done)))
  )
  
  (:durative-action do_tub
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (tub_ready)))
  )
  
  (:durative-action do_shampoo
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s))
                    (at start (tub_ready)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (shampoo_applied)))
  )
  
  (:durative-action do_rinse
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s))
                    (at start (shampoo_applied)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (shampoo_rinsed)))
  )
  
  (:durative-action do_dry
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s))
                    (at start (shampoo_rinsed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (dried_off)))
  )
)
