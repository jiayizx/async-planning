(define (domain restaurant_search)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (phone_tablet_picked)
    (restaurants_searched)
    (options_narrowed)
    (menus_viewed)
    (ratings_viewed)
    (pricing_viewed))
  
  (:durative-action pick_up_device
    :parameters (?s - step)
    :duration (= ?duration 1)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (phone_tablet_picked))))
  
  (:durative-action search_restaurants
    :parameters (?s - step)
    :duration (= ?duration 20)
    :condition (and (at start (step_pending ?s))
                    (at start (phone_tablet_picked)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (restaurants_searched))))
  
  (:durative-action narrow_options
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s))
                    (at start (restaurants_searched)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (options_narrowed))))
  
  (:durative-action view_menus
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s))
                    (at start (options_narrowed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (menus_viewed))))
  
  (:durative-action view_ratings
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s))
                    (at start (options_narrowed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (ratings_viewed))))
  
  (:durative-action view_pricing
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s))
                    (at start (menus_viewed))
                    (at start (ratings_viewed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (pricing_viewed))))
)