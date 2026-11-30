(define (domain impress_girl)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (wardrobe_checked)
    (pickup_lines_found)
    (pickup_lines_memorized)
    (mirror_checked)
    (outfit_assembled)
    (school_arrived)
    (girl_talked)
    (girl_impressed))
  
  (:durative-action look_at_wardrobe
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (wardrobe_checked))))
  
  (:durative-action look_up_pickup_lines
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (pickup_lines_found))))
  
  (:durative-action memorize_pickup_lines
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) 
                    (at start (pickup_lines_found)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (pickup_lines_memorized))))
  
  (:durative-action look_in_mirror
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) 
                    (at start (pickup_lines_memorized))
                    (at start (outfit_assembled)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (mirror_checked))))
  
  (:durative-action put_together_outfit
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) 
                    (at start (wardrobe_checked)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (outfit_assembled))))
  
  (:durative-action walk_to_school
    :parameters (?s - step)
    :duration (= ?duration 1500)
    :condition (and (at start (step_pending ?s)) 
                    (at start (mirror_checked)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (school_arrived))))
  
  (:durative-action talk_to_girl
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (and (at start (step_pending ?s)) 
                    (at start (school_arrived)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (girl_talked))
                 (at end (girl_impressed))))
)