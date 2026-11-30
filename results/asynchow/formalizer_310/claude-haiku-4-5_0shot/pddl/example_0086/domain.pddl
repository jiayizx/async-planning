(define (domain fundraiser)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (bake_done)
    (social_media_setup_done)
    (social_media_sent)
    (money_collected)
    (goal_met)
    (table_setup_done)
    (goods_offered)
  )
  
  (:durative-action do_step1_bake
    :parameters (?s - step)
    :duration (= ?duration 18000)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (bake_done))
    )
  )
  
  (:durative-action do_step2_social_media_setup
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (social_media_setup_done))
    )
  )
  
  (:durative-action do_step3_send_social_media
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (social_media_setup_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (social_media_sent))
    )
  )
  
  (:durative-action do_step4_collect_money
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (social_media_sent))
      (at start (goods_offered))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (money_collected))
    )
  )
  
  (:durative-action do_step5_repeat
    :parameters (?s - step)
    :duration (= ?duration 1728000)
    :condition (and
      (at start (step_pending ?s))
      (at start (money_collected))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (goal_met))
    )
  )
  
  (:durative-action do_step6_setup_table
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and
      (at start (step_pending ?s))
      (at start (bake_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (table_setup_done))
    )
  )
  
  (:durative-action do_step7_offer_goods
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (table_setup_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (goods_offered))
    )
  )
)
