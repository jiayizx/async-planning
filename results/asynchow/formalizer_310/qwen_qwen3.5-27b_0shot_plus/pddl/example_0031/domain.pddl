(define (domain chess_tournament)
  (:requirements :durative-actions)
  
  (:predicates 
    (step_pending ?s)
    (step_done ?s)
    (arrived_at_tournament)
    (checked_in)
    (found_waiting_spot)
    (strategies_reviewed)
    (seated_at_chair)
    (game_played)
    (opponent_congratulated))
  
  (:durative-action go_to_tournament
    :parameters (?s)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (arrived_at_tournament))))
  
  (:durative-action check_in
    :parameters (?s)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s))
                    (at start (arrived_at_tournament)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (checked_in))))
  
  (:durative-action find_waiting_spot
    :parameters (?s)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s))
                    (at start (checked_in)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (found_waiting_spot))))
  
  (:durative-action review_strategies
    :parameters (?s)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s))
                    (at start (checked_in)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (strategies_reviewed))))
  
  (:durative-action go_to_chair
    :parameters (?s)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s))
                    (at start (found_waiting_spot))
                    (at start (strategies_reviewed)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (seated_at_chair))))
  
  (:durative-action play_game
    :parameters (?s)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s))
                    (at start (seated_at_chair)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (game_played))))
  
  (:durative-action congratulate_opponent
    :parameters (?s)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s))
                    (at start (game_played)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (opponent_congratulated))))
)