(define (domain oily_skin_care)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (medical_professional_consulted)
    (face_masks_tried)
    (blotting_pads_used)
    (astringent_considered))
  
  (:durative-action consult_medical_professional
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (medical_professional_consulted))))
  
  (:durative-action try_face_masks
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (and (at start (step_pending ?s)) 
                    (at start (medical_professional_consulted)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (face_masks_tried))))
  
  (:durative-action use_blotting_pads
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and (at start (step_pending ?s)) 
                    (at start (medical_professional_consulted)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (blotting_pads_used))))
  
  (:durative-action consider_astringent
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (and (at start (step_pending ?s)) 
                    (at start (medical_professional_consulted)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (astringent_considered))))
)