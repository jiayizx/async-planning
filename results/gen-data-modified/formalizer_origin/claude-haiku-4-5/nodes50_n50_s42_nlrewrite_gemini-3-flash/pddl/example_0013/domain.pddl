(define (domain aces-up)
  (:requirements :durative-actions)
  (:predicates
    (step1_done)
    (step2_done)
    (step3_done)
    (step4_done)
    (step5_done)
    (step6_done)
    (step7_done)
    (step8_done)
    (step9_done)
    (step10_done)
    (step11_done)
    (step12_done)
    (step13_done)
    (step14_done)
    (step15_done)
    (step16_done)
    (step17_done)
    (step18_done)
    (step19_done)
    (step20_done)
    (step21_done)
    (step22_done)
    (step23_done)
    (step24_done)
    (step25_done)
    (step26_done)
    (step27_done)
    (step28_done)
    (step29_done)
    (step30_done)
    (step31_done)
    (step32_done)
    (step33_done)
    (step34_done)
    (step35_done)
    (step36_done)
    (step37_done)
    (step38_done)
    (step39_done)
    (step40_done)
    (step41_done)
    (step42_done)
    (step43_done)
    (step44_done)
    (step45_done)
    (step46_done)
    (step47_done)
    (step48_done)
    (step49_done)
    (step50_done)
  )

  (:durative-action do_step1
    :parameters ()
    :duration (= ?duration 45)
    :condition (at start (step20_done))
    :effect (at end (step1_done))
  )

  (:durative-action do_step2
    :parameters ()
    :duration (= ?duration 20)
    :condition (and (at start (step9_done)) (at start (step24_done)) (at start (step37_done)))
    :effect (at end (step2_done))
  )

  (:durative-action do_step3
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step3_done))
    :effect (at end (step3_done))
  )

  (:durative-action do_step4
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step15_done)) (at start (step29_done)) (at start (step32_done)) (at start (step43_done)))
    :effect (at end (step4_done))
  )

  (:durative-action do_step5
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step30_done)) (at start (step37_done)))
    :effect (at end (step5_done))
  )

  (:durative-action do_step6
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step3_done)) (at start (step19_done)) (at start (step36_done)) (at start (step48_done)) (at start (step49_done)))
    :effect (at end (step6_done))
  )

  (:durative-action do_step7
    :parameters ()
    :duration (= ?duration 10)
    :condition (and (at start (step3_done)) (at start (step9_done)) (at start (step26_done)) (at start (step45_done)))
    :effect (at end (step7_done))
  )

  (:durative-action do_step8
    :parameters ()
    :duration (= ?duration 5)
    :condition (and (at start (step7_done)) (at start (step23_done)))
    :effect (at end (step8_done))
  )

  (:durative-action do_step9
    :parameters ()
    :duration (= ?duration 5)
    :condition (and (at start (step23_done)) (at start (step25_done)) (at start (step43_done)))
    :effect (at end (step9_done))
  )

  (:durative-action do_step10
    :parameters ()
    :duration (= ?duration 5)
    :condition (and (at start (step1_done)) (at start (step20_done)) (at start (step23_done)) (at start (step24_done)) (at start (step45_done)))
    :effect (at end (step10_done))
  )

  (:durative-action do_step11
    :parameters ()
    :duration (= ?duration 10)
    :condition (and (at start (step8_done)) (at start (step31_done)) (at start (step49_done)))
    :effect (at end (step11_done))
  )

  (:durative-action do_step12
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step25_done)) (at start (step48_done)))
    :effect (at end (step12_done))
  )

  (:durative-action do_step13
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step13_done))
    :effect (at end (step13_done))
  )

  (:durative-action do_step14
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step14_done))
    :effect (at end (step14_done))
  )

  (:durative-action do_step15
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step15_done))
    :effect (at end (step15_done))
  )

  (:durative-action do_step16
    :parameters ()
    :duration (= ?duration 10)
    :condition (and (at start (step1_done)) (at start (step10_done)) (at start (step37_done)))
    :effect (at end (step16_done))
  )

  (:durative-action do_step17
    :parameters ()
    :duration (= ?duration 5)
    :condition (and (at start (step26_done)) (at start (step46_done)))
    :effect (at end (step17_done))
  )

  (:durative-action do_step18
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step50_done))
    :effect (at end (step18_done))
  )

  (:durative-action do_step19
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step19_done))
    :effect (at end (step19_done))
  )

  (:durative-action do_step20
    :parameters ()
    :duration (= ?duration 30)
    :condition (at start (step20_done))
    :effect (at end (step20_done))
  )

  (:durative-action do_step21
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step6_done))
    :effect (at end (step21_done))
  )

  (:durative-action do_step22
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step22_done))
    :effect (at end (step22_done))
  )

  (:durative-action do_step23
    :parameters ()
    :duration (= ?duration 60)
    :condition (at start (step47_done))
    :effect (at end (step23_done))
  )

  (:durative-action do_step24
    :parameters ()
    :duration (= ?duration 15)
    :condition (at start (step32_done))
    :effect (at end (step24_done))
  )

  (:durative-action do_step25
    :parameters ()
    :duration (= ?duration 120)
    :condition (at start (step25_done))
    :effect (at end (step25_done))
  )

  (:durative-action do_step26
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step39_done))
    :effect (at end (step26_done))
  )

  (:durative-action do_step27
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step1_done)) (at start (step22_done)) (at start (step34_done)) (at start (step35_done)))
    :effect (at end (step27_done))
  )

  (:durative-action do_step28
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step25_done)) (at start (step42_done)) (at start (step45_done)))
    :effect (at end (step28_done))
  )

  (:durative-action do_step29
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step30_done))
    :effect (at end (step29_done))
  )

  (:durative-action do_step30
    :parameters ()
    :duration (= ?duration 10)
    :condition (at start (step30_done))
    :effect (at end (step30_done))
  )

  (:durative-action do_step31
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step13_done)) (at start (step24_done)) (at start (step38_done)))
    :effect (at end (step31_done))
  )

  (:durative-action do_step32
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step32_done))
    :effect (at end (step32_done))
  )

  (:durative-action do_step33
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step2_done))
    :effect (at end (step33_done))
  )

  (:durative-action do_step34
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step20_done))
    :effect (at end (step34_done))
  )

  (:durative-action do_step35
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step13_done))
    :effect (at end (step35_done))
  )

  (:durative-action do_step36
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step3_done)) (at start (step4_done)) (at start (step29_done)) (at start (step48_done)))
    :effect (at end (step36_done))
  )

  (:durative-action do_step37
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step15_done)) (at start (step17_done)) (at start (step38_done)))
    :effect (at end (step37_done))
  )

  (:durative-action do_step38
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step38_done))
    :effect (at end (step38_done))
  )

  (:durative-action do_step39
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step15_done))
    :effect (at end (step39_done))
  )

  (:durative-action do_step40
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step2_done)) (at start (step48_done)))
    :effect (at end (step40_done))
  )

  (:durative-action do_step41
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step3_done)) (at start (step23_done)) (at start (step28_done)))
    :effect (at end (step41_done))
  )

  (:durative-action do_step42
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step24_done)) (at start (step34_done)))
    :effect (at end (step42_done))
  )

  (:durative-action do_step43
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step30_done))
    :effect (at end (step43_done))
  )

  (:durative-action do_step44
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step7_done))
    :effect (at end (step44_done))
  )

  (:durative-action do_step45
    :parameters ()
    :duration (= ?duration 15)
    :condition (at start (step45_done))
    :effect (at end (step45_done))
  )

  (:durative-action do_step46
    :parameters ()
    :duration (= ?duration 20)
    :condition (and (at start (step20_done)) (at start (step45_done)))
    :effect (at end (step46_done))
  )

  (:durative-action do_step47
    :parameters ()
    :duration (= ?duration 60)
    :condition (at start (step32_done))
    :effect (at end (step47_done))
  )

  (:durative-action do_step48
    :parameters ()
    :duration (= ?duration 120)
    :condition (at start (step20_done))
    :effect (at end (step48_done))
  )

  (:durative-action do_step49
    :parameters ()
    :duration (= ?duration 3)
    :condition (at start (step49_done))
    :effect (at end (step49_done))
  )

  (:durative-action do_step50
    :parameters ()
    :duration (= ?duration 3)
    :condition (and (at start (step14_done)) (at start (step19_done)) (at start (step21_done)) (at start (step31_done)))
    :effect (at end (step50_done))
  )
)
