(define (domain fishing)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (regulations_searched)
    (license_obtained)
    (equipment_bought)
    (streams_searched)
    (streams_reached)
    (equipment_unpacked)
    (cast_line_done))
  
  (:durative-action search_regulations
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (regulations_searched))))
  
  (:durative-action get_license
    :parameters (?s - step)
    :duration (= ?duration 7200)
    :condition (and (at start (step_pending ?s)) (at start (regulations_searched)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (license_obtained))))
  
  (:durative-action buy_equipment
    :parameters (?s - step)
    :duration (= ?duration 10800)
    :condition (and (at start (step_pending ?s)) (at start (license_obtained)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (equipment_bought))))
  
  (:durative-action search_streams
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)) (at start (license_obtained)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (streams_searched))))
  
  (:durative-action drive_to_streams
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s)) (at start (equipment_bought)) (at start (streams_searched)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (streams_reached))))
  
  (:durative-action unpack_equipment
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)) (at start (streams_reached)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (equipment_unpacked))))
  
  (:durative-action cast_line
    :parameters (?s - step)
    :duration (= ?duration 7200)
    :condition (and (at start (step_pending ?s)) (at start (equipment_unpacked)))
    :effect (and (at start (not (step_pending ?s))) (at end (step_done ?s)) (at end (cast_line_done))))
)