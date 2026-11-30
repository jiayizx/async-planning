(define (domain performing_career)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (research_done)
    (performance_decided)
    (mentoring_complete)
    (free_work_complete)
    (name_made)
    (agent_obtained))
  
  (:durative-action do_step1
    :parameters (?s - step)
    :duration (= ?duration 432000)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (research_done))))
  
  (:durative-action do_step2
    :parameters (?s - step)
    :duration (= ?duration 172800)
    :condition (and (at start (step_pending ?s)) 
                    (at start (research_done)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (performance_decided))))
  
  (:durative-action do_step3
    :parameters (?s - step)
    :duration (= ?duration 94608000)
    :condition (and (at start (step_pending ?s)) 
                    (at start (performance_decided)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (mentoring_complete))))
  
  (:durative-action do_step4
    :parameters (?s - step)
    :duration (= ?duration 31536000)
    :condition (and (at start (step_pending ?s)) 
                    (at start (performance_decided)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (free_work_complete))))
  
  (:durative-action do_step5
    :parameters (?s - step)
    :duration (= ?duration 31536000)
    :condition (and (at start (step_pending ?s)) 
                    (at start (mentoring_complete)) 
                    (at start (free_work_complete)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (name_made))))
  
  (:durative-action do_step6
    :parameters (?s - step)
    :duration (= ?duration 7776000)
    :condition (and (at start (step_pending ?s)) 
                    (at start (name_made)))
    :effect (and (at start (not (step_pending ?s))) 
                 (at end (step_done ?s)) 
                 (at end (agent_obtained))))
)