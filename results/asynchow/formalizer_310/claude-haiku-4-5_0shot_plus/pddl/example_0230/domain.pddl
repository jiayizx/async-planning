(define (domain contact_leah_remini)
  (:requirements :durative-actions :typing)
  (:types step)
  (:predicates
    (step_pending ?s - step)
    (step_done ?s - step)
    (watch_fake_accounts_done)
    (tweet_done)
    (instagram_comment_done)
    (facebook_comment_done)
    (reddit_message_done)
    (contact_complete)
  )
  (:durative-action watch_fake_accounts
    :parameters (?s - step)
    :duration (= ?duration 60)
    :condition (at start (step_pending ?s))
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (watch_fake_accounts_done))
    )
  )
  (:durative-action tweet_leah
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (watch_fake_accounts_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (tweet_done))
    )
  )
  (:durative-action comment_instagram
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (watch_fake_accounts_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (instagram_comment_done))
    )
  )
  (:durative-action comment_facebook
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (watch_fake_accounts_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (facebook_comment_done))
    )
  )
  (:durative-action message_reddit
    :parameters (?s - step)
    :duration (= ?duration 120)
    :condition (and
      (at start (step_pending ?s))
      (at start (watch_fake_accounts_done))
    )
    :effect (and
      (at start (not (step_pending ?s)))
      (at end (step_done ?s))
      (at end (reddit_message_done))
    )
  )
  (:durative-action finalize_contact
    :parameters (?s - step)
    :duration (= ?duration 0)
    :condition (and
      (at start (tweet_done))
      (at start (instagram_comment_done))
      (at start (facebook_comment_done))
      (at start (reddit_message_done))
    )
    :effect (and
      (at end (contact_complete))
    )
  )
)
