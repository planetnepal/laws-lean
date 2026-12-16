; F2b individual
(set-option :produce-unsat-cores true)
(declare-fun a_hi_individual () Real)
(declare-fun |rule!fy2082-83:sch1.1.1.a| () Bool)
(declare-fun b_lo_individual () Real)
(declare-fun |rule!fy2082-83:sch1.1.1.b| () Bool)
(declare-fun c_lo_individual () Real)
(declare-fun |rule!fy2082-83:sch1.1.1.c| () Bool)
(declare-fun d_lo_individual () Real)
(declare-fun |rule!fy2082-83:sch1.1.1.d| () Bool)
(declare-fun rate_a_individual () Real)
(declare-fun rate_b_individual () Real)
(declare-fun rate_c_individual () Real)
(declare-fun fixed_b_individual () Real)
(declare-fun fixed_c_individual () Real)
(declare-fun fixed_d_individual () Real)
(assert (=> |rule!fy2082-83:sch1.1.1.a| (= 50000000.0 a_hi_individual)))
(assert (=> |rule!fy2082-83:sch1.1.1.b| (= 50000000.0 b_lo_individual)))
(assert (=> |rule!fy2082-83:sch1.1.1.c| (= 70000000.0 c_lo_individual)))
(assert (=> |rule!fy2082-83:sch1.1.1.d| (= 100000000.0 d_lo_individual)))
(assert (=> |rule!fy2082-83:sch1.1.1.a| (= (/ 1.0 100.0) rate_a_individual)))
(assert (=> |rule!fy2082-83:sch1.1.1.b| (= (/ 1.0 10.0) rate_b_individual)))
(assert (=> |rule!fy2082-83:sch1.1.1.c| (= (/ 1.0 5.0) rate_c_individual)))
(assert (=> |rule!fy2082-83:sch1.1.1.b| (= 500000.0 fixed_b_individual)))
(assert (=> |rule!fy2082-83:sch1.1.1.c| (= 2500000.0 fixed_c_individual)))
(assert (=> |rule!fy2082-83:sch1.1.1.d| (= 8500000.0 fixed_d_individual)))
(assert (let ((a!1 (= fixed_c_individual
              (+ fixed_b_individual
                 (* rate_b_individual (- c_lo_individual b_lo_individual)))))
      (a!2 (= fixed_d_individual
              (+ fixed_c_individual
                 (* rate_c_individual (- d_lo_individual c_lo_individual))))))
  (not (and (= fixed_b_individual (* rate_a_individual a_hi_individual))
            a!1
            a!2))))

(check-sat-assuming (|rule!fy2082-83:sch1.1.1.a| |rule!fy2082-83:sch1.1.1.b| |rule!fy2082-83:sch1.1.1.c| |rule!fy2082-83:sch1.1.1.d|))
(get-unsat-core)
