(define (domain poker_learning)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (books_read)
    (internet_logged)
    (strategies_researched)
    (friends_practiced)
    (money_played)
    (casino_played))
  
  (:durative-action read_books
    :parameters (?s - step)
    :duration (= ?duration 10368000)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (books_read))))
  
  (:durative-action log_internet
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (internet_logged))))
  
  (:durative-action research_strategies
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (internet_logged)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (strategies_researched))))
  
  (:durative-action practice_friends
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (books_read)) 
                    (at start (strategies_researched)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (friends_practiced))))
  
  (:durative-action play_money
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (friends_practiced)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (money_played))))
  
  (:durative-action play_casino
    :parameters (?s - step)
    :duration (= ?duration 5184000)
    :condition (and (at start (step_pending ?s)) 
                    (at start (money_played)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (casino_played))))
)