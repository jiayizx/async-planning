(define (problem basketball-learning-problem)
  (:domain basketball-learning)
  (:objects
    step1 step2 step3 step4 step5 - step
  )
  (:init
    (step_pending step1)
    (step_pending step2)
    (step_pending step3)
    (step_pending step4)
    (step_pending step5)
  )
  (:goal
    (and
      (step_done step1)
      (step_done step2)
      (step_done step3)
      (step_done step4)
      (step_done step5)
      (hire_coach_done)
      (buy_basketball_done)
      (find_court_done)
      (practice_dribbling_done)
      (practice_shooting_done)
    )
  )
)
