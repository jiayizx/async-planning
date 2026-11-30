(define (domain sim-card-installation)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (sim_card_obtained)
    (screwdriver_obtained)
    (back_unscrewed)
    (back_removed)
    (old_sim_removed)
    (new_sim_installed)
    (back_screwed)
    (installation_complete)
  )
  
  (:durative-action get_sim_card
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (sim_card_obtained))
    )
  )
  
  (:durative-action get_screwdriver
    :parameters (?s - step)
    :duration (= ?duration 20)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (screwdriver_obtained))
    )
  )
  
  (:durative-action unscrew_back
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and
      (at start (step_pending ?s))
      (at start (screwdriver_obtained))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (back_unscrewed))
    )
  )
  
  (:durative-action remove_back
    :parameters (?s - step)
    :duration (= ?duration 25)
    :condition (and
      (at start (step_pending ?s))
      (at start (back_unscrewed))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (back_removed))
    )
  )
  
  (:durative-action remove_old_sim
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and
      (at start (step_pending ?s))
      (at start (back_removed))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (old_sim_removed))
    )
  )
  
  (:durative-action install_new_sim
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and
      (at start (step_pending ?s))
      (at start (sim_card_obtained))
      (at start (old_sim_removed))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (new_sim_installed))
    )
  )
  
  (:durative-action screw_back
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (new_sim_installed))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (back_screwed))
      (at end (installation_complete))
    )
  )
)
