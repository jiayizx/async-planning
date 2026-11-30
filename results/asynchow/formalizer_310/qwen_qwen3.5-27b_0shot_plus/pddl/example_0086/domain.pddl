(define (domain fundraiser)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (bake_sweets_done)
    (fundraiser_setup_done)
    (social_media_sent_done)
    (money_collected_done)
    (goal_met_done)
    (table_setup_done)
    (goods_offered_done))
  
  (:durative-action bake_sweets
    :parameters (?s - step)
    :duration (= ?duration 18000)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (bake_sweets_done))))
  
  (:durative-action setup_fundraiser
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (fundraiser_setup_done))))
  
  (:durative-action send_social_media
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) 
                    (at start (fundraiser_setup_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (social_media_sent_done))))
  
  (:durative-action collect_money
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)) 
                    (at start (social_media_sent_done))
                    (at start (goods_offered_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (money_collected_done))))
  
  (:durative-action repeat_until_goal
    :parameters (?s - step)
    :duration (= ?duration 1728000)
    :condition (and (at start (step_pending ?s)) 
                    (at start (money_collected_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (goal_met_done))))
  
  (:durative-action setup_table
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (bake_sweets_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (table_setup_done))))
  
  (:durative-action offer_goods
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and (at start (step_pending ?s)) 
                    (at start (table_setup_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (goods_offered_done))))
)