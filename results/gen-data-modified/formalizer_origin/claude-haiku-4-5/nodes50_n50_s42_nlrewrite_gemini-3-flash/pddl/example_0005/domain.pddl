(define (domain university-application)
  (:requirements :durative-actions)
  (:predicates
    (step1_pending) (step1_done)
    (step2_pending) (step2_done)
    (step3_pending) (step3_done)
    (step4_pending) (step4_done)
    (step5_pending) (step5_done)
    (step6_pending) (step6_done)
    (step7_pending) (step7_done)
    (step8_pending) (step8_done)
    (step9_pending) (step9_done)
    (step10_pending) (step10_done)
    (step11_pending) (step11_done)
    (step12_pending) (step12_done)
    (step13_pending) (step13_done)
    (step14_pending) (step14_done)
    (step15_pending) (step15_done)
    (step16_pending) (step16_done)
    (step17_pending) (step17_done)
    (step18_pending) (step18_done)
    (step19_pending) (step19_done)
    (step20_pending) (step20_done)
    (step21_pending) (step21_done)
    (step22_pending) (step22_done)
    (step23_pending) (step23_done)
    (step24_pending) (step24_done)
    (step25_pending) (step25_done)
    (step26_pending) (step26_done)
    (step27_pending) (step27_done)
    (step28_pending) (step28_done)
    (step29_pending) (step29_done)
    (step30_pending) (step30_done)
    (step31_pending) (step31_done)
    (step32_pending) (step32_done)
    (step33_pending) (step33_done)
    (step34_pending) (step34_done)
    (step35_pending) (step35_done)
    (step36_pending) (step36_done)
    (step37_pending) (step37_done)
    (step38_pending) (step38_done)
    (step39_pending) (step39_done)
    (step40_pending) (step40_done)
    (step41_pending) (step41_done)
    (step42_pending) (step42_done)
    (step43_pending) (step43_done)
    (step44_pending) (step44_done)
    (step45_pending) (step45_done)
    (step46_pending) (step46_done)
    (step47_pending) (step47_done)
    (step48_pending) (step48_done)
    (step49_pending) (step49_done)
    (step50_pending) (step50_done)
  )

  (:durative-action do_step1
    :parameters ()
    :duration (= ?duration 604800)
    :condition (at start (step1_pending))
    :effect (and (at start (not (step1_pending))) (at end (step1_done)))
  )

  (:durative-action do_step2
    :parameters ()
    :duration (= ?duration 259200)
    :condition (and (at start (step2_pending)) (at start (step1_done)) (at start (step34_done)))
    :effect (and (at start (not (step2_pending))) (at end (step2_done)))
  )

  (:durative-action do_step3
    :parameters ()
    :duration (= ?duration 172800)
    :condition (and (at start (step3_pending)) (at start (step34_done)) (at start (step39_done)))
    :effect (and (at start (not (step3_pending))) (at end (step3_done)))
  )

  (:durative-action do_step4
    :parameters ()
    :duration (= ?duration 1209600)
    :condition (and (at start (step4_pending)) (at start (step8_done)) (at start (step15_done)) (at start (step28_done)) (at start (step39_done)))
    :effect (and (at start (not (step4_pending))) (at end (step4_done)))
  )

  (:durative-action do_step5
    :parameters ()
    :duration (= ?duration 604800)
    :condition (and (at start (step5_pending)) (at start (step27_done)) (at start (step33_done)))
    :effect (and (at start (not (step5_pending))) (at end (step5_done)))
  )

  (:durative-action do_step6
    :parameters ()
    :duration (= ?duration 345600)
    :condition (and (at start (step6_pending)) (at start (step9_done)) (at start (step20_done)) (at start (step36_done)))
    :effect (and (at start (not (step6_pending))) (at end (step6_done)))
  )

  (:durative-action do_step7
    :parameters ()
    :duration (= ?duration 1800)
    :condition (and (at start (step7_pending)) (at start (step11_done)))
    :effect (and (at start (not (step7_pending))) (at end (step7_done)))
  )

  (:durative-action do_step8
    :parameters ()
    :duration (= ?duration 3600)
    :condition (at start (step8_pending))
    :effect (and (at start (not (step8_pending))) (at end (step8_done)))
  )

  (:durative-action do_step9
    :parameters ()
    :duration (= ?duration 432000)
    :condition (at start (step9_pending))
    :effect (and (at start (not (step9_pending))) (at end (step9_done)))
  )

  (:durative-action do_step10
    :parameters ()
    :duration (= ?duration 604800)
    :condition (and (at start (step10_pending)) (at start (step18_done)) (at start (step20_done)) (at start (step34_done)))
    :effect (and (at start (not (step10_pending))) (at end (step10_done)))
  )

  (:durative-action do_step11
    :parameters ()
    :duration (= ?duration 7200)
    :condition (and (at start (step11_pending)) (at start (step8_done)) (at start (step30_done)))
    :effect (and (at start (not (step11_pending))) (at end (step11_done)))
  )

  (:durative-action do_step12
    :parameters ()
    :duration (= ?duration 14400)
    :condition (and (at start (step12_pending)) (at start (step28_done)))
    :effect (and (at start (not (step12_pending))) (at end (step12_done)))
  )

  (:durative-action do_step13
    :parameters ()
    :duration (= ?duration 900)
    :condition (and (at start (step13_pending)) (at start (step7_done)) (at start (step18_done)))
    :effect (and (at start (not (step13_pending))) (at end (step13_done)))
  )

  (:durative-action do_step14
    :parameters ()
    :duration (= ?duration 3600)
    :condition (and (at start (step14_pending)) (at start (step1_done)) (at start (step4_done)) (at start (step26_done)) (at start (step31_done)) (at start (step42_done)))
    :effect (and (at start (not (step14_pending))) (at end (step14_done)))
  )

  (:durative-action do_step15
    :parameters ()
    :duration (= ?duration 604800)
    :condition (at start (step15_pending))
    :effect (and (at start (not (step15_pending))) (at end (step15_done)))
  )

  (:durative-action do_step16
    :parameters ()
    :duration (= ?duration 7200)
    :condition (and (at start (step16_pending)) (at start (step21_done)) (at start (step25_done)) (at start (step35_done)) (at start (step49_done)))
    :effect (and (at start (not (step16_pending))) (at end (step16_done)))
  )

  (:durative-action do_step17
    :parameters ()
    :duration (= ?duration 5184000)
    :condition (and (at start (step17_pending)) (at start (step19_done)))
    :effect (and (at start (not (step17_pending))) (at end (step17_done)))
  )

  (:durative-action do_step18
    :parameters ()
    :duration (= ?duration 172800)
    :condition (at start (step18_pending))
    :effect (and (at start (not (step18_pending))) (at end (step18_done)))
  )

  (:durative-action do_step19
    :parameters ()
    :duration (= ?duration 86400)
    :condition (and (at start (step19_pending)) (at start (step25_done)))
    :effect (and (at start (not (step19_pending))) (at end (step19_done)))
  )

  (:durative-action do_step20
    :parameters ()
    :duration (= ?duration 259200)
    :condition (and (at start (step20_pending)) (at start (step9_done)) (at start (step15_done)) (at start (step28_done)))
    :effect (and (at start (not (step20_pending))) (at end (step20_done)))
  )

  (:durative-action do_step21
    :parameters ()
    :duration (= ?duration 18000)
    :condition (and (at start (step21_pending)) (at start (step2_done)) (at start (step46_done)))
    :effect (and (at start (not (step21_pending))) (at end (step21_done)))
  )

  (:durative-action do_step22
    :parameters ()
    :duration (= ?duration 18000)
    :condition (and (at start (step22_pending)) (at start (step7_done)) (at start (step9_done)) (at start (step34_done)) (at start (step35_done)))
    :effect (and (at start (not (step22_pending))) (at end (step22_done)))
  )

  (:durative-action do_step23
    :parameters ()
    :duration (= ?duration 604800)
    :condition (and (at start (step23_pending)) (at start (step48_done)))
    :effect (and (at start (not (step23_pending))) (at end (step23_done)))
  )

  (:durative-action do_step24
    :parameters ()
    :duration (= ?duration 1814400)
    :condition (at start (step24_pending))
    :effect (and (at start (not (step24_pending))) (at end (step24_done)))
  )

  (:durative-action do_step25
    :parameters ()
    :duration (= ?duration 172800)
    :condition (at start (step25_pending))
    :effect (and (at start (not (step25_pending))) (at end (step25_done)))
  )

  (:durative-action do_step26
    :parameters ()
    :duration (= ?duration 1800)
    :condition (and (at start (step26_pending)) (at start (step12_done)) (at start (step15_done)) (at start (step17_done)) (at start (step24_done)))
    :effect (and (at start (not (step26_pending))) (at end (step26_done)))
  )

  (:durative-action do_step27
    :parameters ()
    :duration (= ?duration 604800)
    :condition (and (at start (step27_pending)) (at start (step38_done)))
    :effect (and (at start (not (step27_pending))) (at end (step27_done)))
  )

  (:durative-action do_step28
    :parameters ()
    :duration (= ?duration 600)
    :condition (at start (step28_pending))
    :effect (and (at start (not (step28_pending))) (at end (step28_done)))
  )

  (:durative-action do_step29
    :parameters ()
    :duration (= ?duration 7200)
    :condition (and (at start (step29_pending)) (at start (step1_done)) (at start (step23_done)) (at start (step28_done)) (at start (step33_done)) (at start (step37_done)) (at start (step42_done)))
    :effect (and (at start (not (step29_pending))) (at end (step29_done)))
  )

  (:durative-action do_step30
    :parameters ()
    :duration (= ?duration 10800)
    :condition (and (at start (step30_pending)) (at start (step25_done)) (at start (step32_done)))
    :effect (and (at start (not (step30_pending))) (at end (step30_done)))
  )

  (:durative-action do_step31
    :parameters ()
    :duration (= ?duration 432000)
    :condition (and (at start (step31_pending)) (at start (step5_done)) (at start (step23_done)))
    :effect (and (at start (not (step31_pending))) (at end (step31_done)))
  )

  (:durative-action do_step32
    :parameters ()
    :duration (= ?duration 3600)
    :condition (at start (step32_pending))
    :effect (and (at start (not (step32_pending))) (at end (step32_done)))
  )

  (:durative-action do_step33
    :parameters ()
    :duration (= ?duration 2592000)
    :condition (and (at start (step33_pending)) (at start (step7_done)) (at start (step28_done)) (at start (step44_done)) (at start (step46_done)))
    :effect (and (at start (not (step33_pending))) (at end (step33_done)))
  )

  (:durative-action do_step34
    :parameters ()
    :duration (= ?duration 14400)
    :condition (and (at start (step34_pending)) (at start (step19_done)))
    :effect (and (at start (not (step34_pending))) (at end (step34_done)))
  )

  (:durative-action do_step35
    :parameters ()
    :duration (= ?duration 345600)
    :condition (and (at start (step35_pending)) (at start (step1_done)) (at start (step24_done)) (at start (step34_done)) (at start (step41_done)) (at start (step46_done)))
    :effect (and (at start (not (step35_pending))) (at end (step35_done)))
  )

  (:durative-action do_step36
    :parameters ()
    :duration (= ?duration 1209600)
    :condition (and (at start (step36_pending)) (at start (step49_done)))
    :effect (and (at start (not (step36_pending))) (at end (step36_done)))
  )

  (:durative-action do_step37
    :parameters ()
    :duration (= ?duration 172800)
    :condition (and (at start (step37_pending)) (at start (step38_done)))
    :effect (and (at start (not (step37_pending))) (at end (step37_done)))
  )

  (:durative-action do_step38
    :parameters ()
    :duration (= ?duration 86400)
    :condition (and (at start (step38_pending)) (at start (step2_done)) (at start (step15_done)))
    :effect (and (at start (not (step38_pending))) (at end (step38_done)))
  )

  (:durative-action do_step39
    :parameters ()
    :duration (= ?duration 259200)
    :condition (and (at start (step39_pending)) (at start (step24_done)))
    :effect (and (at start (not (step39_pending))) (at end (step39_done)))
  )

  (:durative-action do_step40
    :parameters ()
    :duration (= ?duration 2592000)
    :condition (and (at start (step40_pending)) (at start (step13_done)) (at start (step15_done)) (at start (step37_done)) (at start (step42_done)))
    :effect (and (at start (not (step40_pending))) (at end (step40_done)))
  )

  (:durative-action do_step41
    :parameters ()
    :duration (= ?duration 21600)
    :condition (and (at start (step41_pending)) (at start (step24_done)))
    :effect (and (at start (not (step41_pending))) (at end (step41_done)))
  )

  (:durative-action do_step42
    :parameters ()
    :duration (= ?duration 7200)
    :condition (and (at start (step42_pending)) (at start (step1_done)) (at start (step2_done)) (at start (step19_done)))
    :effect (and (at start (not (step42_pending))) (at end (step42_done)))
  )

  (:durative-action do_step43
    :parameters ()
    :duration (= ?duration 86400)
    :condition (and (at start (step43_pending)) (at start (step50_done)))
    :effect (and (at start (not (step43_pending))) (at end (step43_done)))
  )

  (:durative-action do_step44
    :parameters ()
    :duration (= ?duration 600)
    :condition (and (at start (step44_pending)) (at start (step6_done)) (at start (step17_done)) (at start (step32_done)))
    :effect (and (at start (not (step44_pending))) (at end (step44_done)))
  )

  (:durative-action do_step45
    :parameters ()
    :duration (= ?duration 900)
    :condition (and (at start (step45_pending)) (at start (step35_done)))
    :effect (and (at start (not (step45_pending))) (at end (step45_done)))
  )

  (:durative-action do_step46
    :parameters ()
    :duration (= ?duration 604800)
    :condition (and (at start (step46_pending)) (at start (step1_done)) (at start (step12_done)) (at start (step49_done)) (at start (step48_done)))
    :effect (and (at start (not (step46_pending))) (at end (step46_done)))
  )

  (:durative-action do_step47
    :parameters ()
    :duration (= ?duration 7200)
    :condition (and (at start (step47_pending)) (at start (step36_done)))
    :effect (and (at start (not (step47_pending))) (at end (step47_done)))
  )

  (:durative-action do_step48
    :parameters ()
    :duration (= ?duration 10800)
    :condition (at start (step48_pending))
    :effect (and (at start (not (step48_pending))) (at end (step48_done)))
  )

  (:durative-action do_step49
    :parameters ()
    :duration (= ?duration 172800)
    :condition (and (at start (step49_pending)) (at start (step17_done)))
    :effect (and (at start (not (step49_pending))) (at end (step49_done)))
  )

  (:durative-action do_step50
    :parameters ()
    :duration (= ?duration 2592000)
    :condition (and (at start (step50_pending)) (at start (step22_done)))
    :effect (and (at start (not (step50_pending))) (at end (step50_done)))
  )
)
