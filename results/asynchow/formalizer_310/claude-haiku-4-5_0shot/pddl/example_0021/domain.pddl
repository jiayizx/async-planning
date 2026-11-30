(define (domain video-game-setup)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (system_picked)
    (internet_searched)
    (games_ordered)
    (system_setup)
    (interesting_games_found)
    (ready_to_play)
  )
  
  (:durative-action pick_system
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (system_picked))
    )
  )
  
  (:durative-action search_internet
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and
      (at start (step_pending ?s))
      (at start (system_picked))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (internet_searched))
    )
  )
  
  (:durative-action find_interesting_games
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and
      (at start (step_pending ?s))
      (at start (system_picked))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (interesting_games_found))
    )
  )
  
  (:durative-action order_games_and_system
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (internet_searched))
      (at start (interesting_games_found))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (games_ordered))
    )
  )
  
  (:durative-action setup_system
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and
      (at start (step_pending ?s))
      (at start (games_ordered))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (system_setup))
      (at end (ready_to_play))
    )
  )
)
