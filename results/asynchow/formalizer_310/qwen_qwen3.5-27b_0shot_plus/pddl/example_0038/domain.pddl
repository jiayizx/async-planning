(define (domain thanksgiving_planning)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (asked_friends ?s - step)
    (thought_special ?s - step)
    (searched_internet ?s - step)
    (drove_to_store ?s - step)
    (bought_supplies ?s - step)
    (baked_food ?s - step)
    (setup_supplies ?s - step)
  )
  
  (:durative-action ask_friends
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (asked_friends ?s)))
  )
  
  (:durative-action think_special
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s))
                    (at start (asked_friends ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (thought_special ?s)))
  )
  
  (:durative-action search_internet
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s))
                    (at start (asked_friends ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (searched_internet ?s)))
  )
  
  (:durative-action drive_to_store
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s))
                    (at start (thought_special ?s))
                    (at start (searched_internet ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (drove_to_store ?s)))
  )
  
  (:durative-action buy_supplies
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s))
                    (at start (drove_to_store ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (bought_supplies ?s)))
  )
  
  (:durative-action bake_food
    :parameters (?s - step)
    :duration (= ?duration 10800)
    :condition (and (at start (step_pending ?s))
                    (at start (bought_supplies ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (baked_food ?s)))
  )
  
  (:durative-action setup_supplies
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s))
                    (at start (baked_food ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (setup_supplies ?s)))
  )
)
