(define (domain recipe_learning)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (decide_to_learn_done)
    (sit_down_done)
    (turn_on_computer_done)
    (navigate_to_site_done)
    (search_recipes_done)
    (decide_best_recipe_done)
    (print_recipe_done))
  
  (:durative-action decide_to_learn
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (decide_to_learn_done))))
  
  (:durative-action sit_down
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and (at start (step_pending ?s)) 
                    (at start (decide_to_learn_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (sit_down_done))))
  
  (:durative-action turn_on_computer
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and (at start (step_pending ?s)) 
                    (at start (sit_down_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (turn_on_computer_done))))
  
  (:durative-action navigate_to_site
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)) 
                    (at start (turn_on_computer_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (navigate_to_site_done))))
  
  (:durative-action search_recipes
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (navigate_to_site_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (search_recipes_done))))
  
  (:durative-action decide_best_recipe
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) 
                    (at start (navigate_to_site_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (decide_best_recipe_done))))
  
  (:durative-action print_recipe
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)) 
                    (at start (search_recipes_done)) 
                    (at start (decide_best_recipe_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (print_recipe_done))))
)