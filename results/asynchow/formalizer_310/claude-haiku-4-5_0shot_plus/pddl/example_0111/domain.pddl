(define (domain haunted_house_setup)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (go_to_store_done)
    (buy_supplies_done)
    (design_layout_done)
    (get_tools_done)
    (look_for_supplies_done)
    (setup_complete)
  )
  
  (:durative-action do_step1_go_to_store
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (go_to_store_done))
    )
  )
  
  (:durative-action do_step2_buy_supplies
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (look_for_supplies_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (buy_supplies_done))
    )
  )
  
  (:durative-action do_step3_design_layout
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (design_layout_done))
    )
  )
  
  (:durative-action do_step4_get_tools
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (design_layout_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (get_tools_done))
    )
  )
  
  (:durative-action do_step5_look_for_supplies
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and
      (at start (step_pending ?s))
      (at start (go_to_store_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (look_for_supplies_done))
    )
  )
)
