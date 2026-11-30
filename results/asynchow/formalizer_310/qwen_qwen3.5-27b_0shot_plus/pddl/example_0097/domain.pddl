(define (domain church_choir)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (clothing_gathered)
    (voice_warmed)
    (verses_sung)
    (ready_for_church)
    (arrived_at_church)
    (waiting_complete))
  
  (:durative-action gather_clothing
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (clothing_gathered))))
  
  (:durative-action warm_up_voice
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) (at start (arrived_at_church)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (voice_warmed))))
  
  (:durative-action sing_verses
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and (at start (step_pending ?s)) (at start (voice_warmed)) (at start (waiting_complete)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (verses_sung))))
  
  (:durative-action get_ready
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and (at start (step_pending ?s)) (at start (clothing_gathered)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (ready_for_church))))
  
  (:durative-action drive_to_church
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) (at start (ready_for_church)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (arrived_at_church))))
  
  (:durative-action wait_for_singing
    :parameters (?s - step)
    :duration (= ?duration 3000)
    :condition (and (at start (step_pending ?s)) (at start (arrived_at_church)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (waiting_complete))))
)