; F1a royalty
(set-option :produce-unsat-cores true)
(declare-fun pool_ra () Int)
(declare-fun floor_ra_federation () Int)
(declare-fun |rule!sch4:floor| () Bool)
(declare-fun floor_ra_province () Int)
(declare-fun floor_ra_local () Int)
(declare-fun share_ra_province () Int)
(declare-fun rule!F1-round=holder-keeps@sch4 () Bool)
(declare-fun share_ra_local () Int)
(declare-fun share_ra_federation () Int)
(declare-fun floor_ra_province_P1 () Int)
(declare-fun |rule!sch4.explanation1:floor| () Bool)
(declare-fun floor_ra_province_P2 () Int)
(declare-fun share_ra_province_P1 () Int)
(declare-fun rule!F1-round=holder-keeps@sch4.explanation1 () Bool)
(declare-fun share_ra_province_P2 () Int)
(declare-fun floor_ra_local_M1 () Int)
(declare-fun floor_ra_local_M2 () Int)
(declare-fun share_ra_local_M1 () Int)
(declare-fun share_ra_local_M2 () Int)
(declare-fun share_ra_federation_total () Int)
(assert (>= pool_ra 0))
(assert (let ((a!1 (and (<= (* 4 floor_ra_federation) (* 2 pool_ra))
                (< (* 2 pool_ra) (+ (* 4 floor_ra_federation) 4)))))
  (=> |rule!sch4:floor| a!1)))
(assert (let ((a!1 (and (<= (* 4 floor_ra_province) (* 1 pool_ra))
                (< (* 1 pool_ra) (+ (* 4 floor_ra_province) 4)))))
  (=> |rule!sch4:floor| a!1)))
(assert (let ((a!1 (and (<= (* 4 floor_ra_local) (* 1 pool_ra))
                (< (* 1 pool_ra) (+ (* 4 floor_ra_local) 4)))))
  (=> |rule!sch4:floor| a!1)))
(assert (=> rule!F1-round=holder-keeps@sch4 (= share_ra_province floor_ra_province)))
(assert (=> rule!F1-round=holder-keeps@sch4 (= share_ra_local floor_ra_local)))
(assert (=> rule!F1-round=holder-keeps@sch4
    (= share_ra_federation (- pool_ra (+ share_ra_province share_ra_local)))))
(assert (>= share_ra_province 0))
(assert (let ((a!1 (and (<= (* 3 floor_ra_province_P1) (* 2 share_ra_province))
                (< (* 2 share_ra_province) (+ (* 3 floor_ra_province_P1) 3)))))
  (=> |rule!sch4.explanation1:floor| a!1)))
(assert (let ((a!1 (and (<= (* 3 floor_ra_province_P2) (* 1 share_ra_province))
                (< (* 1 share_ra_province) (+ (* 3 floor_ra_province_P2) 3)))))
  (=> |rule!sch4.explanation1:floor| a!1)))
(assert (=> rule!F1-round=holder-keeps@sch4.explanation1
    (= share_ra_province_P1 floor_ra_province_P1)))
(assert (=> rule!F1-round=holder-keeps@sch4.explanation1
    (= share_ra_province_P2 floor_ra_province_P2)))
(assert (>= share_ra_local 0))
(assert (let ((a!1 (and (<= (* 2 floor_ra_local_M1) (* 1 share_ra_local))
                (< (* 1 share_ra_local) (+ (* 2 floor_ra_local_M1) 2)))))
  (=> |rule!sch4.explanation1:floor| a!1)))
(assert (let ((a!1 (and (<= (* 2 floor_ra_local_M2) (* 1 share_ra_local))
                (< (* 1 share_ra_local) (+ (* 2 floor_ra_local_M2) 2)))))
  (=> |rule!sch4.explanation1:floor| a!1)))
(assert (=> rule!F1-round=holder-keeps@sch4.explanation1
    (= share_ra_local_M1 floor_ra_local_M1)))
(assert (=> rule!F1-round=holder-keeps@sch4.explanation1
    (= share_ra_local_M2 floor_ra_local_M2)))
(assert (let ((a!1 (= share_ra_federation_total
              (+ share_ra_federation
                 (- share_ra_province
                    (+ share_ra_province_P1 share_ra_province_P2))
                 (- share_ra_local (+ share_ra_local_M1 share_ra_local_M2))))))
  (=> rule!F1-round=holder-keeps@sch4.explanation1 a!1)))
(assert (distinct (+ share_ra_federation_total
             share_ra_province_P1
             share_ra_province_P2
             share_ra_local_M1
             share_ra_local_M2)
          pool_ra))

(check-sat-assuming (|rule!sch4:floor| rule!F1-round=holder-keeps@sch4 |rule!sch4.explanation1:floor| rule!F1-round=holder-keeps@sch4.explanation1))
(get-unsat-core)
