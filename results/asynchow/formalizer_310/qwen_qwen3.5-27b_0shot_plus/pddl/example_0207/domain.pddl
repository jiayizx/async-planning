(define (domain look_good_party)
  (:requirements :durative-actions :typing)
  
  (:types step)
  
  (:predicates 
    (step_pending ?s - step)
    (step_done ?s - step)
    (scheduled_party)
    (hands_feet_groomed)
    (hair_appointment_made)
    (transport_figured))
  
  (:durative-action schedule_party
    :parameters (?s - step)
    :duration (= ?duration 900)
    :condition (at start (step_pending ?s))
    :effect (and 
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (scheduled_party))))
  
  (:durative-action groom_hands_feet
    :parameters (?s - step)
    :duration (= ?duration 3600)
    :condition (and 
      (at start (step_pending ?s))
      (at start (scheduled_party)))
    :effect (and 
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (hands_feet_groomed))))
  
  (:durative-action make_hair_appointment
    :parameters (?s - step)
    :duration (= ?duration 7200)
    :condition (and 
      (at start (step_pending ?s))
      (at start (scheduled_party)))
    :effect (and 
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (hair_appointment_made))))
  
  (:durative-action figure_transport
    :parameters (?s - step)
    :duration (= ?duration 1800)
    :condition (and 
      (at start (step_pending ?s))
      (at start (scheduled_party)))
    :effect (and 
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (transport_figured))))
)