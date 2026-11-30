(define (domain prune_cherry_tree)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (shears_prepared)
    (tree_measured)
    (trunk_cut))
  
  (:durative-action sterilize_sharpen_shears
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (shears_prepared))))
  
  (:durative-action measure_tree
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (tree_measured))))
  
  (:durative-action cut_trunk
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)) (at start (shears_prepared)) (at start (tree_measured)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (trunk_cut))))
)