(define (domain conjugate-puedo)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (learn_phrases_done)
    (yo_puedo_done)
    (tu_puedes_done)
    (el_ella_puede_done)
    (nosotros_emos_done)
    (ustedes_pueden_done)
    (ellos_ellas_pueden_done)
  )
  (:durative-action learn_common_phrases
    :parameters (?s - step)
    :duration (= ?duration 600)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (learn_phrases_done))
    )
  )
  (:durative-action say_yo_puedo
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (learn_phrases_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (yo_puedo_done))
    )
  )
  (:durative-action say_tu_puedes
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (learn_phrases_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (tu_puedes_done))
    )
  )
  (:durative-action choose_el_ella_puede
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (learn_phrases_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (el_ella_puede_done))
    )
  )
  (:durative-action add_nosotros_emos
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (learn_phrases_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (nosotros_emos_done))
    )
  )
  (:durative-action say_ustedes_pueden
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (learn_phrases_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (ustedes_pueden_done))
    )
  )
  (:durative-action choose_ellos_ellas_pueden
    :parameters (?s - step)
    :duration (= ?duration 300)
    :condition (and
      (at start (step_pending ?s))
      (at start (learn_phrases_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (ellos_ellas_pueden_done))
    )
  )
)
