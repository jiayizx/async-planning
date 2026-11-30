(define (domain poker-learning)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (read_books_done)
    (internet_logged_done)
    (strategies_researched_done)
    (practice_with_friends_done)
    (play_for_money_done)
    (casino_play_done)
  )
  (:durative-action read_poker_books
    :parameters (?s - step)
    :duration (= ?duration 10368000)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (read_books_done))
    )
  )
  (:durative-action log_onto_internet
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (internet_logged_done))
    )
  )
  (:durative-action research_strategies
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and
      (at start (step_pending ?s))
      (at start (internet_logged_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (strategies_researched_done))
    )
  )
  (:durative-action practice_with_friends
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and
      (at start (step_pending ?s))
      (at start (read_books_done))
      (at start (strategies_researched_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (practice_with_friends_done))
    )
  )
  (:durative-action play_for_money
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and
      (at start (step_pending ?s))
      (at start (practice_with_friends_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (play_for_money_done))
    )
  )
  (:durative-action play_in_casino
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and
      (at start (step_pending ?s))
      (at start (play_for_money_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (casino_play_done))
    )
  )
)
