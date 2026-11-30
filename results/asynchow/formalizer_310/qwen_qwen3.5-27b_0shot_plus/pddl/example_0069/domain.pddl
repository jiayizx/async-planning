(define (domain get_into_car)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (bed_exited)
    (outfit_prepared)
    (bathroom_reached)
    (shower_taken)
    (shower_exited)
    (clothes_worn)
    (car_reached))
  
  (:durative-action get_out_of_bed
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (at start (step_pending ?s))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (bed_exited))))
  
  (:durative-action prepare_outfit
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)) (at start (bed_exited)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (outfit_prepared))))
  
  (:durative-action go_to_bathroom
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (outfit_prepared)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (bathroom_reached))))
  
  (:durative-action take_shower
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) (at start (bathroom_reached)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (shower_taken))))
  
  (:durative-action get_out_of_shower
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (bathroom_reached)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (shower_exited))))
  
  (:durative-action put_on_clothes
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) (at start (shower_taken)) (at start (shower_exited)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (clothes_worn))))
  
  (:durative-action go_to_car
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) (at start (clothes_worn)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (car_reached))))
)