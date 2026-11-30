(define (domain laundry)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (fabric_softener_bought)
    (laundry_detergent_bought)
    (dirty_clothes_gathered)
    (washing_machine_opened)
    (clothes_in_machine)
    (detergent_added)
    (washing_machine_on)
  )

  (:durative-action buy_fabric_softener
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (fabric_softener_bought))
    )
  )

  (:durative-action buy_laundry_detergent
    :parameters (?s - step)
    :duration (= ?duration 1200)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (laundry_detergent_bought))
    )
  )

  (:durative-action gather_dirty_clothes
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (fabric_softener_bought))
      (at start (laundry_detergent_bought))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (dirty_clothes_gathered))
    )
  )

  (:durative-action open_washing_machine
    :parameters (?s - step)
    :duration (= ?duration 20)
    :condition (and
      (at start (step_pending ?s))
      (at start (dirty_clothes_gathered))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (washing_machine_opened))
    )
  )

  (:durative-action put_clothes_in_washing_machine
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (and
      (at start (step_pending ?s))
      (at start (washing_machine_opened))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (clothes_in_machine))
    )
  )

  (:durative-action add_laundry_detergent
    :parameters (?s - step)
    :duration (= ?duration 30)
    :condition (and
      (at start (step_pending ?s))
      (at start (washing_machine_opened))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (detergent_added))
    )
  )

  (:durative-action turn_on_washing_machine
    :parameters (?s - step)
    :duration (= ?duration 20)
    :condition (and
      (at start (step_pending ?s))
      (at start (clothes_in_machine))
      (at start (detergent_added))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (washing_machine_on))
    )
  )
)
