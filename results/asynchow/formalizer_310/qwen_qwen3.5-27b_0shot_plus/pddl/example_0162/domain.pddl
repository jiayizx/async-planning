(define (domain name_change_divorce)
  (:requirements :durative-actions :typing)
  
  (:predicates 
    (step1_pending)
    (step1_done)
    (step2_pending)
    (step2_done)
    (step3_pending)
    (step3_done)
    (step4_pending)
    (step4_done)
    (divorce_petition_submitted)
    (ssc_updated)
    (license_updated)
    (passport_updated))
  
  (:durative-action step1_divorce_petition
    :parameters ()
    :duration (= ?duration 7776000)
    :condition (and (at start (step1_pending)))
    :effect (and (at start (not (step1_pending))) 
                 (at end (step1_done)) 
                 (at end (divorce_petition_submitted))))
  
  (:durative-action step2_ssc
    :parameters ()
    :duration (= ?duration 2419200)
    :condition (and (at start (step2_pending)) 
                    (at start (divorce_petition_submitted)))
    :effect (and (at start (not (step2_pending))) 
                 (at end (step2_done)) 
                 (at end (ssc_updated))))
  
  (:durative-action step3_license
    :parameters ()
    :duration (= ?duration 3628800)
    :condition (and (at start (step3_pending)) 
                    (at start (divorce_petition_submitted)))
    :effect (and (at start (not (step3_pending))) 
                 (at end (step3_done)) 
                 (at end (license_updated))))
  
  (:durative-action step4_passport
    :parameters ()
    :duration (= ?duration 3628800)
    :condition (and (at start (step4_pending)) 
                    (at start (divorce_petition_submitted)))
    :effect (and (at start (not (step4_pending))) 
                 (at end (step4_done)) 
                 (at end (passport_updated))))
)