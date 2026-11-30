(define (domain pool_construction)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (financed)
    (contractor_hired)
    (contract_made)
    (money_transferred)
    (job_monitored)
  )
  
  (:durative-action get_financed
    :parameters (?s - step)
    :duration (= ?duration 604800)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (financed)))
  )
  
  (:durative-action hire_contractor
    :parameters (?s - step)
    :duration (= ?duration 259200)
    :condition (and (at start (step_pending ?s)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (contractor_hired)))
  )
  
  (:durative-action make_contract
    :parameters (?s - step)
    :duration (= ?duration 86400)
    :condition (and (at start (step_pending ?s))
                    (at start (financed))
                    (at start (contractor_hired)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (contract_made)))
  )
  
  (:durative-action transfer_money
    :parameters (?s - step)
    :duration (= ?duration 86400)
    :condition (and (at start (step_pending ?s))
                    (at start (contract_made)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (money_transferred)))
  )
  
  (:durative-action monitor_job
    :parameters (?s - step)
    :duration (= ?duration 2592000)
    :condition (and (at start (step_pending ?s))
                    (at start (money_transferred)))
    :effect (and (at start (not (step_pending ?s)))
                 (at end (step_done ?s))
                 (at end (job_monitored)))
  )
)