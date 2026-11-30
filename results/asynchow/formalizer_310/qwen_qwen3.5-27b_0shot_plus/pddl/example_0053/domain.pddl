(define (domain nature_experience)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (take_week_off_done)
    (drive_to_park_done)
    (hike_with_supplies_done)
    (live_off_land_done)
    (stay_away_electronics_done)
  )
  
  (:durative-action take_week_off
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (take_week_off_done)))
  )
  
  (:durative-action drive_to_park
    :parameters (?s - step)
    :duration (= ?duration 10800)
    :condition (and (at start (step_pending ?s))
                    (at start (take_week_off_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (drive_to_park_done)))
  )
  
  (:durative-action hike_with_supplies
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s))
                    (at start (drive_to_park_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (hike_with_supplies_done)))
  )
  
  (:durative-action live_off_land
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s))
                    (at start (hike_with_supplies_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (live_off_land_done)))
  )
  
  (:durative-action stay_away_electronics
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s))
                    (at start (hike_with_supplies_done)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (stay_away_electronics_done)))
  )
)