; C3 (narrow): an LGOA s11 function no Schedule 8/9 item covers
(set-option :produce-unsat-cores true)
(declare-datatypes ((Fn4 0)) (((s11.2.a.1) (s11.2.a.2.a) (s11.2.a.2.b) (s11.2.a.2.c) (s11.2.a.2.d) (s11.2.a.2.e) (s11.2.a.2.f) (s11.2.a.2.g) (s11.2.a.2.h) (s11.2.a.2.i) (s11.2.a.2.j) (s11.2.a.2.k) (s11.2.a.2.l) (s11.2.b.1) (s11.2.b.2) (s11.2.b.3) (s11.2.b.4) (s11.2.b.5) (s11.2.b.6) (s11.2.b.7) (s11.2.c.1) (s11.2.c.2) (s11.2.d.1) (s11.2.d.2) (s11.2.d.3) (s11.2.d.4) (s11.2.d.5) (s11.2.d.6) (s11.2.d.7) (s11.2.d.8) (s11.2.d.9) (s11.2.d.10) (s11.2.d.11) (s11.2.d.12) (s11.2.d.13) (s11.2.e.1) (s11.2.e.2) (s11.2.e.3) (s11.2.e.4) (s11.2.e.5) (s11.2.e.6) (s11.2.e.7) (s11.2.f.1) (s11.2.f.2) (s11.2.f.3) (s11.2.f.4) (s11.2.f.5) (s11.2.g.1) (s11.2.g.2) (s11.2.g.3) (s11.2.g.4) (s11.2.g.5) (s11.2.g.6) (s11.2.g.7) (s11.2.g.8) (s11.2.g.9) (s11.2.g.10) (s11.2.g.11) (s11.2.g.12) (s11.2.g.13) (s11.2.h.1) (s11.2.h.2) (s11.2.h.3) (s11.2.h.4) (s11.2.h.5) (s11.2.h.6) (s11.2.h.7) (s11.2.h.8) (s11.2.h.9) (s11.2.h.10) (s11.2.h.11) (s11.2.h.12) (s11.2.h.13) (s11.2.h.14) (s11.2.h.15) (s11.2.h.16) (s11.2.h.17) (s11.2.h.18) (s11.2.h.19) (s11.2.h.20) (s11.2.h.21) (s11.2.h.22) (s11.2.h.23) (s11.2.i.1) (s11.2.i.2) (s11.2.i.3) (s11.2.i.4) (s11.2.i.5) (s11.2.i.6) (s11.2.i.7) (s11.2.i.8) (s11.2.i.9) (s11.2.i.10) (s11.2.i.11) (s11.2.i.12) (s11.2.j.1) (s11.2.j.2) (s11.2.j.3) (s11.2.j.4) (s11.2.j.5) (s11.2.j.6) (s11.2.j.7) (s11.2.j.8) (s11.2.j.9) (s11.2.j.10) (s11.2.j.11) (s11.2.j.12) (s11.2.j.13) (s11.2.j.14) (s11.2.j.15) (s11.2.j.16) (s11.2.j.17) (s11.2.j.18) (s11.2.j.19) (s11.2.k.1) (s11.2.k.2) (s11.2.k.3) (s11.2.k.4) (s11.2.k.5) (s11.2.l.1) (s11.2.l.2) (s11.2.l.3) (s11.2.l.4) (s11.2.l.5) (s11.2.l.6) (s11.2.l.7) (s11.2.l.8) (s11.2.l.9) (s11.2.m.1) (s11.2.m.2) (s11.2.m.3) (s11.2.m.4) (s11.2.m.5) (s11.2.m.6) (s11.2.m.7) (s11.2.n.1) (s11.2.n.2) (s11.2.n.3) (s11.2.n.4) (s11.2.n.5) (s11.2.n.6) (s11.2.o.1) (s11.2.o.2) (s11.2.o.3) (s11.2.o.4) (s11.2.o.5) (s11.2.o.6) (s11.2.o.7) (s11.2.o.8) (s11.2.o.9) (s11.2.o.10) (s11.2.o.11) (s11.2.o.12) (s11.2.o.13) (s11.2.p.1) (s11.2.p.2) (s11.2.p.3) (s11.2.p.4) (s11.2.p.5) (s11.2.p.6) (s11.2.q.1) (s11.2.q.2) (s11.2.q.3) (s11.2.q.4) (s11.2.q.5) (s11.2.q.6) (s11.2.q.7) (s11.2.q.8) (s11.2.q.9) (s11.2.r.1) (s11.2.r.2) (s11.2.r.3) (s11.2.r.4) (s11.2.r.5) (s11.2.r.6) (s11.2.r.7) (s11.2.r.8) (s11.2.r.9) (s11.2.r.10) (s11.2.s.1) (s11.2.s.2) (s11.2.s.3) (s11.2.s.4) (s11.2.s.5) (s11.2.s.6) (s11.2.s.7) (s11.2.t.1) (s11.2.t.2) (s11.2.t.3) (s11.2.t.4) (s11.2.t.5) (s11.2.t.6) (s11.2.t.7) (s11.2.t.8) (s11.2.t.9) (s11.2.t.10) (s11.2.t.11) (s11.2.t.11a) (s11.2.t.12) (s11.2.u.1) (s11.2.u.2) (s11.2.u.3) (s11.2.u.4) (s11.2.u.5) (s11.2.u.6) (s11.2.u.7) (s11.2.u.8) (s11.2.v.1) (s11.2.v.2) (s11.2.v.3) (s11.2.v.4) (s11.2.v.5) (s11.4.a.1) (s11.4.a.2) (s11.4.a.3) (s11.4.a.4) (s11.4.a.5) (s11.4.a.6) (s11.4.b.1) (s11.4.b.2) (s11.4.b.3) (s11.4.b.4) (s11.4.b.5) (s11.4.b.6) (s11.4.b.7) (s11.4.b.8) (s11.4.b.9) (s11.4.b.10) (s11.4.b.11) (s11.4.b.12) (s11.4.b.13) (s11.4.b.14) (s11.4.b.15) (s11.4.b.16) (s11.4.b.17) (s11.4.c.1) (s11.4.c.2) (s11.4.c.3) (s11.4.d.1) (s11.4.d.2) (s11.4.d.3) (s11.4.d.4) (s11.4.d.5) (s11.4.e.1) (s11.4.e.2) (s11.4.e.3) (s11.4.e.4) (s11.4.e.5) (s11.4.e.6) (s11.4.e.7) (s11.4.e.8) (s11.4.e.9) (s11.4.e.10) (s11.4.e.11) (s11.4.e.12) (s11.4.e.13) (s11.4.e.14) (s11.4.e.15) (s11.4.e.16) (s11.4.e.17) (s11.4.e.18) (s11.4.e.19) (s11.4.e.20) (s11.4.e.21) (s11.4.e.22) (s11.4.e.23) (s11.4.e.24) (s11.4.e.25) (s11.4.e.26) (s11.4.f.1) (s11.4.f.2) (s11.4.f.3) (s11.4.f.4) (s11.4.f.5) (s11.4.f.6) (s11.4.g.1) (s11.4.g.2) (s11.4.g.3) (s11.4.h) (s11.4.i.1) (s11.4.i.2) (s11.4.j.1) (s11.4.j.2) (s11.4.k.1) (s11.4.k.2) (s11.4.k.3) (s11.4.l.1) (s11.4.l.2) (s11.5.a.1) (s11.5.a.2) (s11.5.a.3) (s11.5.b.1) (s11.5.b.2) (s11.5.c.1) (s11.5.c.2) (s11.5.d.1) (s11.5.d.2))))
(declare-fun uncovered_broad (Fn4) Bool)
(declare-fun |rule!C3:reader-B-witness| () Bool)
(declare-fun uncovered_narrow (Fn4) Bool)
(declare-fun |rule!C3:reader-A-witness| () Bool)
(declare-fun |rule!C3:narrow-includes-broad| () Bool)
(declare-fun |rule!C3:closure| () Bool)
(declare-fun covered (Fn4) Bool)
(declare-fun |rule!s11:s11.2.a| () Bool)
(declare-fun |rule!s11:s11.2.b| () Bool)
(declare-fun |rule!s11:s11.2.c| () Bool)
(declare-fun |rule!s11:s11.2.d| () Bool)
(declare-fun |rule!s11:s11.2.e| () Bool)
(declare-fun |rule!s11:s11.2.f| () Bool)
(declare-fun |rule!s11:s11.2.g| () Bool)
(declare-fun |rule!s11:s11.2.h| () Bool)
(declare-fun |rule!s11:s11.2.i| () Bool)
(declare-fun |rule!s11:s11.2.j| () Bool)
(declare-fun |rule!s11:s11.2.k| () Bool)
(declare-fun |rule!s11:s11.2.l| () Bool)
(declare-fun |rule!s11:s11.2.m| () Bool)
(declare-fun |rule!s11:s11.2.n| () Bool)
(declare-fun |rule!s11:s11.2.o| () Bool)
(declare-fun |rule!s11:s11.2.p| () Bool)
(declare-fun |rule!s11:s11.2.q| () Bool)
(declare-fun |rule!s11:s11.2.r| () Bool)
(declare-fun |rule!s11:s11.2.s| () Bool)
(declare-fun |rule!s11:s11.2.t| () Bool)
(declare-fun |rule!s11:s11.2.u| () Bool)
(declare-fun |rule!s11:s11.2.v| () Bool)
(declare-fun |rule!s11:s11.4.a| () Bool)
(declare-fun |rule!s11:s11.4.b| () Bool)
(declare-fun |rule!s11:s11.4.c| () Bool)
(declare-fun |rule!s11:s11.4.d| () Bool)
(declare-fun |rule!s11:s11.4.e| () Bool)
(declare-fun |rule!s11:s11.4.f| () Bool)
(declare-fun |rule!s11:s11.4.g| () Bool)
(declare-fun |rule!s11:s11.4.h| () Bool)
(declare-fun |rule!s11:s11.4.i| () Bool)
(declare-fun |rule!s11:s11.4.j| () Bool)
(declare-fun |rule!s11:s11.4.k| () Bool)
(declare-fun |rule!s11:s11.4.l| () Bool)
(declare-fun |rule!s11:s11.5.a| () Bool)
(declare-fun |rule!s11:s11.5.b| () Bool)
(declare-fun |rule!s11:s11.5.c| () Bool)
(declare-fun |rule!s11:s11.5.d| () Bool)
(declare-fun f () Fn4)
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.1) (uncovered_narrow s11.2.a.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.1) (or false (uncovered_broad s11.2.a.1)))))
(assert (let ((a!1 (= (covered s11.2.a.1) (and true (not (uncovered_narrow s11.2.a.1))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.a) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.a))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.a) (uncovered_narrow s11.2.a.2.a))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.a) (or false (uncovered_broad s11.2.a.2.a)))))
(assert (let ((a!1 (= (covered s11.2.a.2.a)
              (and true (not (uncovered_narrow s11.2.a.2.a))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.b) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.b))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.b) (uncovered_narrow s11.2.a.2.b))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.b) (or false (uncovered_broad s11.2.a.2.b)))))
(assert (let ((a!1 (= (covered s11.2.a.2.b)
              (and true (not (uncovered_narrow s11.2.a.2.b))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.c) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.c))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.c) (uncovered_narrow s11.2.a.2.c))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.c) (or false (uncovered_broad s11.2.a.2.c)))))
(assert (let ((a!1 (= (covered s11.2.a.2.c)
              (and true (not (uncovered_narrow s11.2.a.2.c))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.d) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.d))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.d) (uncovered_narrow s11.2.a.2.d))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.d) (or false (uncovered_broad s11.2.a.2.d)))))
(assert (let ((a!1 (= (covered s11.2.a.2.d)
              (and true (not (uncovered_narrow s11.2.a.2.d))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.e) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.e))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.e) (uncovered_narrow s11.2.a.2.e))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.e) (or false (uncovered_broad s11.2.a.2.e)))))
(assert (let ((a!1 (= (covered s11.2.a.2.e)
              (and true (not (uncovered_narrow s11.2.a.2.e))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.f) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.f))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.f) (uncovered_narrow s11.2.a.2.f))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.f) (or false (uncovered_broad s11.2.a.2.f)))))
(assert (let ((a!1 (= (covered s11.2.a.2.f)
              (and true (not (uncovered_narrow s11.2.a.2.f))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.g) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.g))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.g) (uncovered_narrow s11.2.a.2.g))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.g) (or false (uncovered_broad s11.2.a.2.g)))))
(assert (let ((a!1 (= (covered s11.2.a.2.g)
              (and true (not (uncovered_narrow s11.2.a.2.g))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.h) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.h))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.h) (uncovered_narrow s11.2.a.2.h))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.h) (or false (uncovered_broad s11.2.a.2.h)))))
(assert (let ((a!1 (= (covered s11.2.a.2.h)
              (and true (not (uncovered_narrow s11.2.a.2.h))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.i) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.i))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.i) (uncovered_narrow s11.2.a.2.i))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.i) (or false (uncovered_broad s11.2.a.2.i)))))
(assert (let ((a!1 (= (covered s11.2.a.2.i)
              (and true (not (uncovered_narrow s11.2.a.2.i))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.j) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.j))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.j) (uncovered_narrow s11.2.a.2.j))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.j) (or false (uncovered_broad s11.2.a.2.j)))))
(assert (let ((a!1 (= (covered s11.2.a.2.j)
              (and true (not (uncovered_narrow s11.2.a.2.j))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.k) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.k))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.k) (uncovered_narrow s11.2.a.2.k))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.k) (or false (uncovered_broad s11.2.a.2.k)))))
(assert (let ((a!1 (= (covered s11.2.a.2.k)
              (and true (not (uncovered_narrow s11.2.a.2.k))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.a.2.l) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.a.2.l))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.a.2.l) (uncovered_narrow s11.2.a.2.l))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.a.2.l) (or false (uncovered_broad s11.2.a.2.l)))))
(assert (let ((a!1 (= (covered s11.2.a.2.l)
              (and true (not (uncovered_narrow s11.2.a.2.l))))))
  (=> |rule!s11:s11.2.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.b.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.b.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.b.1) (uncovered_narrow s11.2.b.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.b.1) (or false (uncovered_broad s11.2.b.1)))))
(assert (let ((a!1 (= (covered s11.2.b.1) (and true (not (uncovered_narrow s11.2.b.1))))))
  (=> |rule!s11:s11.2.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.b.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.b.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.b.2) (uncovered_narrow s11.2.b.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.b.2) (or false (uncovered_broad s11.2.b.2)))))
(assert (let ((a!1 (= (covered s11.2.b.2) (and true (not (uncovered_narrow s11.2.b.2))))))
  (=> |rule!s11:s11.2.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.b.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.b.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.b.3) (uncovered_narrow s11.2.b.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.b.3) (or false (uncovered_broad s11.2.b.3)))))
(assert (let ((a!1 (= (covered s11.2.b.3) (and true (not (uncovered_narrow s11.2.b.3))))))
  (=> |rule!s11:s11.2.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.b.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.b.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.b.4) (uncovered_narrow s11.2.b.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.b.4) (or false (uncovered_broad s11.2.b.4)))))
(assert (let ((a!1 (= (covered s11.2.b.4) (and true (not (uncovered_narrow s11.2.b.4))))))
  (=> |rule!s11:s11.2.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.b.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.b.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.b.5) (uncovered_narrow s11.2.b.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.b.5) (or false (uncovered_broad s11.2.b.5)))))
(assert (let ((a!1 (= (covered s11.2.b.5) (and true (not (uncovered_narrow s11.2.b.5))))))
  (=> |rule!s11:s11.2.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.b.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.b.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.b.6) (uncovered_narrow s11.2.b.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.b.6) (or false (uncovered_broad s11.2.b.6)))))
(assert (let ((a!1 (= (covered s11.2.b.6) (and true (not (uncovered_narrow s11.2.b.6))))))
  (=> |rule!s11:s11.2.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.b.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.b.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.b.7) (uncovered_narrow s11.2.b.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.b.7) (or false (uncovered_broad s11.2.b.7)))))
(assert (let ((a!1 (= (covered s11.2.b.7) (and true (not (uncovered_narrow s11.2.b.7))))))
  (=> |rule!s11:s11.2.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.c.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.c.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.c.1) (uncovered_narrow s11.2.c.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.c.1) (or false (uncovered_broad s11.2.c.1)))))
(assert (let ((a!1 (= (covered s11.2.c.1) (and true (not (uncovered_narrow s11.2.c.1))))))
  (=> |rule!s11:s11.2.c| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.c.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.c.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.c.2) (uncovered_narrow s11.2.c.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.c.2) (or false (uncovered_broad s11.2.c.2)))))
(assert (let ((a!1 (= (covered s11.2.c.2) (and true (not (uncovered_narrow s11.2.c.2))))))
  (=> |rule!s11:s11.2.c| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.1) (uncovered_narrow s11.2.d.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.1) (or false (uncovered_broad s11.2.d.1)))))
(assert (let ((a!1 (= (covered s11.2.d.1) (and true (not (uncovered_narrow s11.2.d.1))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.2) (uncovered_narrow s11.2.d.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.2) (or false (uncovered_broad s11.2.d.2)))))
(assert (let ((a!1 (= (covered s11.2.d.2) (and true (not (uncovered_narrow s11.2.d.2))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.3) (uncovered_narrow s11.2.d.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.3) (or false (uncovered_broad s11.2.d.3)))))
(assert (let ((a!1 (= (covered s11.2.d.3) (and true (not (uncovered_narrow s11.2.d.3))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.4) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.d.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.4) (uncovered_narrow s11.2.d.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.4) (or true (uncovered_broad s11.2.d.4)))))
(assert (let ((a!1 (= (covered s11.2.d.4) (and true (not (uncovered_narrow s11.2.d.4))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.5) (uncovered_narrow s11.2.d.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.5) (or false (uncovered_broad s11.2.d.5)))))
(assert (let ((a!1 (= (covered s11.2.d.5) (and true (not (uncovered_narrow s11.2.d.5))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.6) (uncovered_narrow s11.2.d.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.6) (or false (uncovered_broad s11.2.d.6)))))
(assert (let ((a!1 (= (covered s11.2.d.6) (and true (not (uncovered_narrow s11.2.d.6))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.7) (uncovered_narrow s11.2.d.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.7) (or false (uncovered_broad s11.2.d.7)))))
(assert (let ((a!1 (= (covered s11.2.d.7) (and true (not (uncovered_narrow s11.2.d.7))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.8) (uncovered_narrow s11.2.d.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.8) (or false (uncovered_broad s11.2.d.8)))))
(assert (let ((a!1 (= (covered s11.2.d.8) (and true (not (uncovered_narrow s11.2.d.8))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.9) (uncovered_narrow s11.2.d.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.9) (or false (uncovered_broad s11.2.d.9)))))
(assert (let ((a!1 (= (covered s11.2.d.9) (and true (not (uncovered_narrow s11.2.d.9))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.10) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.10) (uncovered_narrow s11.2.d.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.10) (or false (uncovered_broad s11.2.d.10)))))
(assert (let ((a!1 (= (covered s11.2.d.10)
              (and true (not (uncovered_narrow s11.2.d.10))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.11) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.11))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.11) (uncovered_narrow s11.2.d.11))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.11) (or false (uncovered_broad s11.2.d.11)))))
(assert (let ((a!1 (= (covered s11.2.d.11)
              (and true (not (uncovered_narrow s11.2.d.11))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.12) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.12))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.12) (uncovered_narrow s11.2.d.12))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.12) (or false (uncovered_broad s11.2.d.12)))))
(assert (let ((a!1 (= (covered s11.2.d.12)
              (and true (not (uncovered_narrow s11.2.d.12))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.d.13) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.d.13))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.d.13) (uncovered_narrow s11.2.d.13))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.d.13) (or false (uncovered_broad s11.2.d.13)))))
(assert (let ((a!1 (= (covered s11.2.d.13)
              (and true (not (uncovered_narrow s11.2.d.13))))))
  (=> |rule!s11:s11.2.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.e.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.e.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.e.1) (uncovered_narrow s11.2.e.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.e.1) (or false (uncovered_broad s11.2.e.1)))))
(assert (let ((a!1 (= (covered s11.2.e.1) (and true (not (uncovered_narrow s11.2.e.1))))))
  (=> |rule!s11:s11.2.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.e.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.e.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.e.2) (uncovered_narrow s11.2.e.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.e.2) (or false (uncovered_broad s11.2.e.2)))))
(assert (let ((a!1 (= (covered s11.2.e.2) (and true (not (uncovered_narrow s11.2.e.2))))))
  (=> |rule!s11:s11.2.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.e.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.e.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.e.3) (uncovered_narrow s11.2.e.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.e.3) (or false (uncovered_broad s11.2.e.3)))))
(assert (let ((a!1 (= (covered s11.2.e.3) (and true (not (uncovered_narrow s11.2.e.3))))))
  (=> |rule!s11:s11.2.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.e.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.e.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.e.4) (uncovered_narrow s11.2.e.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.e.4) (or false (uncovered_broad s11.2.e.4)))))
(assert (let ((a!1 (= (covered s11.2.e.4) (and true (not (uncovered_narrow s11.2.e.4))))))
  (=> |rule!s11:s11.2.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.e.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.e.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.e.5) (uncovered_narrow s11.2.e.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.e.5) (or false (uncovered_broad s11.2.e.5)))))
(assert (let ((a!1 (= (covered s11.2.e.5) (and true (not (uncovered_narrow s11.2.e.5))))))
  (=> |rule!s11:s11.2.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.e.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.e.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.e.6) (uncovered_narrow s11.2.e.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.e.6) (or false (uncovered_broad s11.2.e.6)))))
(assert (let ((a!1 (= (covered s11.2.e.6) (and true (not (uncovered_narrow s11.2.e.6))))))
  (=> |rule!s11:s11.2.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.e.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.e.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.e.7) (uncovered_narrow s11.2.e.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.e.7) (or false (uncovered_broad s11.2.e.7)))))
(assert (let ((a!1 (= (covered s11.2.e.7) (and true (not (uncovered_narrow s11.2.e.7))))))
  (=> |rule!s11:s11.2.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.f.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.f.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.f.1) (uncovered_narrow s11.2.f.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.f.1) (or false (uncovered_broad s11.2.f.1)))))
(assert (let ((a!1 (= (covered s11.2.f.1) (and true (not (uncovered_narrow s11.2.f.1))))))
  (=> |rule!s11:s11.2.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.f.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.f.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.f.2) (uncovered_narrow s11.2.f.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.f.2) (or false (uncovered_broad s11.2.f.2)))))
(assert (let ((a!1 (= (covered s11.2.f.2) (and true (not (uncovered_narrow s11.2.f.2))))))
  (=> |rule!s11:s11.2.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.f.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.f.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.f.3) (uncovered_narrow s11.2.f.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.f.3) (or false (uncovered_broad s11.2.f.3)))))
(assert (let ((a!1 (= (covered s11.2.f.3) (and true (not (uncovered_narrow s11.2.f.3))))))
  (=> |rule!s11:s11.2.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.f.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.f.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.f.4) (uncovered_narrow s11.2.f.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.f.4) (or false (uncovered_broad s11.2.f.4)))))
(assert (let ((a!1 (= (covered s11.2.f.4) (and true (not (uncovered_narrow s11.2.f.4))))))
  (=> |rule!s11:s11.2.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.f.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.f.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.f.5) (uncovered_narrow s11.2.f.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.f.5) (or false (uncovered_broad s11.2.f.5)))))
(assert (let ((a!1 (= (covered s11.2.f.5) (and true (not (uncovered_narrow s11.2.f.5))))))
  (=> |rule!s11:s11.2.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.g.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.1) (uncovered_narrow s11.2.g.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.1) (or false (uncovered_broad s11.2.g.1)))))
(assert (let ((a!1 (= (covered s11.2.g.1) (and true (not (uncovered_narrow s11.2.g.1))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.g.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.2) (uncovered_narrow s11.2.g.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.2) (or false (uncovered_broad s11.2.g.2)))))
(assert (let ((a!1 (= (covered s11.2.g.2) (and true (not (uncovered_narrow s11.2.g.2))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.g.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.3) (uncovered_narrow s11.2.g.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.3) (or false (uncovered_broad s11.2.g.3)))))
(assert (let ((a!1 (= (covered s11.2.g.3) (and true (not (uncovered_narrow s11.2.g.3))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.g.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.4) (uncovered_narrow s11.2.g.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.4) (or false (uncovered_broad s11.2.g.4)))))
(assert (let ((a!1 (= (covered s11.2.g.4) (and true (not (uncovered_narrow s11.2.g.4))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.g.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.5) (uncovered_narrow s11.2.g.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.5) (or true (uncovered_broad s11.2.g.5)))))
(assert (let ((a!1 (= (covered s11.2.g.5) (and true (not (uncovered_narrow s11.2.g.5))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.6) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.g.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.6) (uncovered_narrow s11.2.g.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.6) (or true (uncovered_broad s11.2.g.6)))))
(assert (let ((a!1 (= (covered s11.2.g.6) (and true (not (uncovered_narrow s11.2.g.6))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.g.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.7) (uncovered_narrow s11.2.g.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.7) (or false (uncovered_broad s11.2.g.7)))))
(assert (let ((a!1 (= (covered s11.2.g.7) (and true (not (uncovered_narrow s11.2.g.7))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.g.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.8) (uncovered_narrow s11.2.g.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.8) (or false (uncovered_broad s11.2.g.8)))))
(assert (let ((a!1 (= (covered s11.2.g.8) (and true (not (uncovered_narrow s11.2.g.8))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.g.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.9) (uncovered_narrow s11.2.g.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.9) (or true (uncovered_broad s11.2.g.9)))))
(assert (let ((a!1 (= (covered s11.2.g.9) (and true (not (uncovered_narrow s11.2.g.9))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.10) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.g.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.10) (uncovered_narrow s11.2.g.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.10) (or true (uncovered_broad s11.2.g.10)))))
(assert (let ((a!1 (= (covered s11.2.g.10)
              (and true (not (uncovered_narrow s11.2.g.10))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.11) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.g.11))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.11) (uncovered_narrow s11.2.g.11))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.11) (or false (uncovered_broad s11.2.g.11)))))
(assert (let ((a!1 (= (covered s11.2.g.11)
              (and true (not (uncovered_narrow s11.2.g.11))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.12) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.g.12))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.12) (uncovered_narrow s11.2.g.12))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.12) (or false (uncovered_broad s11.2.g.12)))))
(assert (let ((a!1 (= (covered s11.2.g.12)
              (and true (not (uncovered_narrow s11.2.g.12))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.g.13) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.g.13))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.g.13) (uncovered_narrow s11.2.g.13))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.g.13) (or false (uncovered_broad s11.2.g.13)))))
(assert (let ((a!1 (= (covered s11.2.g.13)
              (and true (not (uncovered_narrow s11.2.g.13))))))
  (=> |rule!s11:s11.2.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.1) (uncovered_narrow s11.2.h.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.1) (or false (uncovered_broad s11.2.h.1)))))
(assert (let ((a!1 (= (covered s11.2.h.1) (and true (not (uncovered_narrow s11.2.h.1))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.2) (uncovered_narrow s11.2.h.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.2) (or false (uncovered_broad s11.2.h.2)))))
(assert (let ((a!1 (= (covered s11.2.h.2) (and true (not (uncovered_narrow s11.2.h.2))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.3) (uncovered_narrow s11.2.h.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.3) (or false (uncovered_broad s11.2.h.3)))))
(assert (let ((a!1 (= (covered s11.2.h.3) (and true (not (uncovered_narrow s11.2.h.3))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.4) (uncovered_narrow s11.2.h.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.4) (or false (uncovered_broad s11.2.h.4)))))
(assert (let ((a!1 (= (covered s11.2.h.4) (and true (not (uncovered_narrow s11.2.h.4))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.5) (uncovered_narrow s11.2.h.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.5) (or false (uncovered_broad s11.2.h.5)))))
(assert (let ((a!1 (= (covered s11.2.h.5) (and true (not (uncovered_narrow s11.2.h.5))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.6) (uncovered_narrow s11.2.h.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.6) (or false (uncovered_broad s11.2.h.6)))))
(assert (let ((a!1 (= (covered s11.2.h.6) (and true (not (uncovered_narrow s11.2.h.6))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.7) (uncovered_narrow s11.2.h.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.7) (or false (uncovered_broad s11.2.h.7)))))
(assert (let ((a!1 (= (covered s11.2.h.7) (and true (not (uncovered_narrow s11.2.h.7))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.8) (uncovered_narrow s11.2.h.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.8) (or false (uncovered_broad s11.2.h.8)))))
(assert (let ((a!1 (= (covered s11.2.h.8) (and true (not (uncovered_narrow s11.2.h.8))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.9) (uncovered_narrow s11.2.h.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.9) (or false (uncovered_broad s11.2.h.9)))))
(assert (let ((a!1 (= (covered s11.2.h.9) (and true (not (uncovered_narrow s11.2.h.9))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.10) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.10) (uncovered_narrow s11.2.h.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.10) (or false (uncovered_broad s11.2.h.10)))))
(assert (let ((a!1 (= (covered s11.2.h.10)
              (and true (not (uncovered_narrow s11.2.h.10))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.11) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.11))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.11) (uncovered_narrow s11.2.h.11))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.11) (or false (uncovered_broad s11.2.h.11)))))
(assert (let ((a!1 (= (covered s11.2.h.11)
              (and true (not (uncovered_narrow s11.2.h.11))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.12) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.12))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.12) (uncovered_narrow s11.2.h.12))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.12) (or false (uncovered_broad s11.2.h.12)))))
(assert (let ((a!1 (= (covered s11.2.h.12)
              (and true (not (uncovered_narrow s11.2.h.12))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.13) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.13))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.13) (uncovered_narrow s11.2.h.13))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.13) (or false (uncovered_broad s11.2.h.13)))))
(assert (let ((a!1 (= (covered s11.2.h.13)
              (and true (not (uncovered_narrow s11.2.h.13))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.14) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.14))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.14) (uncovered_narrow s11.2.h.14))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.14) (or false (uncovered_broad s11.2.h.14)))))
(assert (let ((a!1 (= (covered s11.2.h.14)
              (and true (not (uncovered_narrow s11.2.h.14))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.15) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.15))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.15) (uncovered_narrow s11.2.h.15))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.15) (or false (uncovered_broad s11.2.h.15)))))
(assert (let ((a!1 (= (covered s11.2.h.15)
              (and true (not (uncovered_narrow s11.2.h.15))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.16) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.16))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.16) (uncovered_narrow s11.2.h.16))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.16) (or false (uncovered_broad s11.2.h.16)))))
(assert (let ((a!1 (= (covered s11.2.h.16)
              (and true (not (uncovered_narrow s11.2.h.16))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.17) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.17))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.17) (uncovered_narrow s11.2.h.17))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.17) (or false (uncovered_broad s11.2.h.17)))))
(assert (let ((a!1 (= (covered s11.2.h.17)
              (and true (not (uncovered_narrow s11.2.h.17))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.18) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.18))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.18) (uncovered_narrow s11.2.h.18))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.18) (or false (uncovered_broad s11.2.h.18)))))
(assert (let ((a!1 (= (covered s11.2.h.18)
              (and true (not (uncovered_narrow s11.2.h.18))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.19) true)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.19))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.19) (uncovered_narrow s11.2.h.19))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.19) (or false (uncovered_broad s11.2.h.19)))))
(assert (let ((a!1 (= (covered s11.2.h.19)
              (and true (not (uncovered_narrow s11.2.h.19))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.20) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.20))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.20) (uncovered_narrow s11.2.h.20))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.20) (or false (uncovered_broad s11.2.h.20)))))
(assert (let ((a!1 (= (covered s11.2.h.20)
              (and true (not (uncovered_narrow s11.2.h.20))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.21) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.21))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.21) (uncovered_narrow s11.2.h.21))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.21) (or false (uncovered_broad s11.2.h.21)))))
(assert (let ((a!1 (= (covered s11.2.h.21)
              (and true (not (uncovered_narrow s11.2.h.21))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.22) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.22))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.22) (uncovered_narrow s11.2.h.22))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.22) (or false (uncovered_broad s11.2.h.22)))))
(assert (let ((a!1 (= (covered s11.2.h.22)
              (and true (not (uncovered_narrow s11.2.h.22))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.h.23) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.h.23))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.h.23) (uncovered_narrow s11.2.h.23))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.h.23) (or false (uncovered_broad s11.2.h.23)))))
(assert (let ((a!1 (= (covered s11.2.h.23)
              (and true (not (uncovered_narrow s11.2.h.23))))))
  (=> |rule!s11:s11.2.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.1) (uncovered_narrow s11.2.i.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.1) (or false (uncovered_broad s11.2.i.1)))))
(assert (let ((a!1 (= (covered s11.2.i.1) (and true (not (uncovered_narrow s11.2.i.1))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.2) (uncovered_narrow s11.2.i.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.2) (or false (uncovered_broad s11.2.i.2)))))
(assert (let ((a!1 (= (covered s11.2.i.2) (and true (not (uncovered_narrow s11.2.i.2))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.3) (uncovered_narrow s11.2.i.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.3) (or false (uncovered_broad s11.2.i.3)))))
(assert (let ((a!1 (= (covered s11.2.i.3) (and true (not (uncovered_narrow s11.2.i.3))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.4) (uncovered_narrow s11.2.i.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.4) (or false (uncovered_broad s11.2.i.4)))))
(assert (let ((a!1 (= (covered s11.2.i.4) (and true (not (uncovered_narrow s11.2.i.4))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.5) (uncovered_narrow s11.2.i.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.5) (or false (uncovered_broad s11.2.i.5)))))
(assert (let ((a!1 (= (covered s11.2.i.5) (and true (not (uncovered_narrow s11.2.i.5))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.6) (uncovered_narrow s11.2.i.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.6) (or false (uncovered_broad s11.2.i.6)))))
(assert (let ((a!1 (= (covered s11.2.i.6) (and true (not (uncovered_narrow s11.2.i.6))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.7) (uncovered_narrow s11.2.i.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.7) (or false (uncovered_broad s11.2.i.7)))))
(assert (let ((a!1 (= (covered s11.2.i.7) (and true (not (uncovered_narrow s11.2.i.7))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.8) (uncovered_narrow s11.2.i.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.8) (or false (uncovered_broad s11.2.i.8)))))
(assert (let ((a!1 (= (covered s11.2.i.8) (and true (not (uncovered_narrow s11.2.i.8))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.9) (uncovered_narrow s11.2.i.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.9) (or false (uncovered_broad s11.2.i.9)))))
(assert (let ((a!1 (= (covered s11.2.i.9) (and true (not (uncovered_narrow s11.2.i.9))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.10) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.10) (uncovered_narrow s11.2.i.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.10) (or false (uncovered_broad s11.2.i.10)))))
(assert (let ((a!1 (= (covered s11.2.i.10)
              (and true (not (uncovered_narrow s11.2.i.10))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.11) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.11))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.11) (uncovered_narrow s11.2.i.11))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.11) (or false (uncovered_broad s11.2.i.11)))))
(assert (let ((a!1 (= (covered s11.2.i.11)
              (and true (not (uncovered_narrow s11.2.i.11))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.i.12) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.i.12))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.i.12) (uncovered_narrow s11.2.i.12))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.i.12) (or false (uncovered_broad s11.2.i.12)))))
(assert (let ((a!1 (= (covered s11.2.i.12)
              (and true (not (uncovered_narrow s11.2.i.12))))))
  (=> |rule!s11:s11.2.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.1) (uncovered_narrow s11.2.j.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.1) (or false (uncovered_broad s11.2.j.1)))))
(assert (let ((a!1 (= (covered s11.2.j.1) (and true (not (uncovered_narrow s11.2.j.1))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.2) (uncovered_narrow s11.2.j.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.2) (or false (uncovered_broad s11.2.j.2)))))
(assert (let ((a!1 (= (covered s11.2.j.2) (and true (not (uncovered_narrow s11.2.j.2))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.j.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.3) (uncovered_narrow s11.2.j.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.3) (or true (uncovered_broad s11.2.j.3)))))
(assert (let ((a!1 (= (covered s11.2.j.3) (and true (not (uncovered_narrow s11.2.j.3))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.4) (uncovered_narrow s11.2.j.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.4) (or false (uncovered_broad s11.2.j.4)))))
(assert (let ((a!1 (= (covered s11.2.j.4) (and true (not (uncovered_narrow s11.2.j.4))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.j.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.5) (uncovered_narrow s11.2.j.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.5) (or true (uncovered_broad s11.2.j.5)))))
(assert (let ((a!1 (= (covered s11.2.j.5) (and true (not (uncovered_narrow s11.2.j.5))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.j.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.6) (uncovered_narrow s11.2.j.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.6) (or true (uncovered_broad s11.2.j.6)))))
(assert (let ((a!1 (= (covered s11.2.j.6) (and true (not (uncovered_narrow s11.2.j.6))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.7) (uncovered_narrow s11.2.j.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.7) (or false (uncovered_broad s11.2.j.7)))))
(assert (let ((a!1 (= (covered s11.2.j.7) (and true (not (uncovered_narrow s11.2.j.7))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.8) (uncovered_narrow s11.2.j.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.8) (or false (uncovered_broad s11.2.j.8)))))
(assert (let ((a!1 (= (covered s11.2.j.8) (and true (not (uncovered_narrow s11.2.j.8))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.9) (uncovered_narrow s11.2.j.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.9) (or false (uncovered_broad s11.2.j.9)))))
(assert (let ((a!1 (= (covered s11.2.j.9) (and true (not (uncovered_narrow s11.2.j.9))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.10) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.j.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.10) (uncovered_narrow s11.2.j.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.10) (or true (uncovered_broad s11.2.j.10)))))
(assert (let ((a!1 (= (covered s11.2.j.10)
              (and true (not (uncovered_narrow s11.2.j.10))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.11) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.11))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.11) (uncovered_narrow s11.2.j.11))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.11) (or false (uncovered_broad s11.2.j.11)))))
(assert (let ((a!1 (= (covered s11.2.j.11)
              (and true (not (uncovered_narrow s11.2.j.11))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.12) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.12))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.12) (uncovered_narrow s11.2.j.12))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.12) (or false (uncovered_broad s11.2.j.12)))))
(assert (let ((a!1 (= (covered s11.2.j.12)
              (and true (not (uncovered_narrow s11.2.j.12))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.13) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.13))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.13) (uncovered_narrow s11.2.j.13))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.13) (or false (uncovered_broad s11.2.j.13)))))
(assert (let ((a!1 (= (covered s11.2.j.13)
              (and true (not (uncovered_narrow s11.2.j.13))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.14) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.14))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.14) (uncovered_narrow s11.2.j.14))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.14) (or false (uncovered_broad s11.2.j.14)))))
(assert (let ((a!1 (= (covered s11.2.j.14)
              (and true (not (uncovered_narrow s11.2.j.14))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.15) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.15))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.15) (uncovered_narrow s11.2.j.15))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.15) (or false (uncovered_broad s11.2.j.15)))))
(assert (let ((a!1 (= (covered s11.2.j.15)
              (and true (not (uncovered_narrow s11.2.j.15))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.16) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.16))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.16) (uncovered_narrow s11.2.j.16))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.16) (or false (uncovered_broad s11.2.j.16)))))
(assert (let ((a!1 (= (covered s11.2.j.16)
              (and true (not (uncovered_narrow s11.2.j.16))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.17) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.17))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.17) (uncovered_narrow s11.2.j.17))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.17) (or false (uncovered_broad s11.2.j.17)))))
(assert (let ((a!1 (= (covered s11.2.j.17)
              (and true (not (uncovered_narrow s11.2.j.17))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.18) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.18))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.18) (uncovered_narrow s11.2.j.18))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.18) (or false (uncovered_broad s11.2.j.18)))))
(assert (let ((a!1 (= (covered s11.2.j.18)
              (and true (not (uncovered_narrow s11.2.j.18))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.j.19) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.j.19))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.j.19) (uncovered_narrow s11.2.j.19))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.j.19) (or false (uncovered_broad s11.2.j.19)))))
(assert (let ((a!1 (= (covered s11.2.j.19)
              (and true (not (uncovered_narrow s11.2.j.19))))))
  (=> |rule!s11:s11.2.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.k.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.k.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.k.1) (uncovered_narrow s11.2.k.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.k.1) (or false (uncovered_broad s11.2.k.1)))))
(assert (let ((a!1 (= (covered s11.2.k.1) (and true (not (uncovered_narrow s11.2.k.1))))))
  (=> |rule!s11:s11.2.k| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.k.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.k.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.k.2) (uncovered_narrow s11.2.k.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.k.2) (or false (uncovered_broad s11.2.k.2)))))
(assert (let ((a!1 (= (covered s11.2.k.2) (and true (not (uncovered_narrow s11.2.k.2))))))
  (=> |rule!s11:s11.2.k| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.k.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.k.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.k.3) (uncovered_narrow s11.2.k.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.k.3) (or false (uncovered_broad s11.2.k.3)))))
(assert (let ((a!1 (= (covered s11.2.k.3) (and true (not (uncovered_narrow s11.2.k.3))))))
  (=> |rule!s11:s11.2.k| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.k.4) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.k.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.k.4) (uncovered_narrow s11.2.k.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.k.4) (or true (uncovered_broad s11.2.k.4)))))
(assert (let ((a!1 (= (covered s11.2.k.4) (and true (not (uncovered_narrow s11.2.k.4))))))
  (=> |rule!s11:s11.2.k| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.k.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.k.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.k.5) (uncovered_narrow s11.2.k.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.k.5) (or false (uncovered_broad s11.2.k.5)))))
(assert (let ((a!1 (= (covered s11.2.k.5) (and true (not (uncovered_narrow s11.2.k.5))))))
  (=> |rule!s11:s11.2.k| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.l.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.l.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.l.1) (uncovered_narrow s11.2.l.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.l.1) (or false (uncovered_broad s11.2.l.1)))))
(assert (let ((a!1 (= (covered s11.2.l.1) (and true (not (uncovered_narrow s11.2.l.1))))))
  (=> |rule!s11:s11.2.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.l.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.l.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.l.2) (uncovered_narrow s11.2.l.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.l.2) (or false (uncovered_broad s11.2.l.2)))))
(assert (let ((a!1 (= (covered s11.2.l.2) (and true (not (uncovered_narrow s11.2.l.2))))))
  (=> |rule!s11:s11.2.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.l.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.l.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.l.3) (uncovered_narrow s11.2.l.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.l.3) (or false (uncovered_broad s11.2.l.3)))))
(assert (let ((a!1 (= (covered s11.2.l.3) (and true (not (uncovered_narrow s11.2.l.3))))))
  (=> |rule!s11:s11.2.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.l.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.l.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.l.4) (uncovered_narrow s11.2.l.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.l.4) (or false (uncovered_broad s11.2.l.4)))))
(assert (let ((a!1 (= (covered s11.2.l.4) (and true (not (uncovered_narrow s11.2.l.4))))))
  (=> |rule!s11:s11.2.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.l.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.l.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.l.5) (uncovered_narrow s11.2.l.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.l.5) (or false (uncovered_broad s11.2.l.5)))))
(assert (let ((a!1 (= (covered s11.2.l.5) (and true (not (uncovered_narrow s11.2.l.5))))))
  (=> |rule!s11:s11.2.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.l.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.l.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.l.6) (uncovered_narrow s11.2.l.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.l.6) (or false (uncovered_broad s11.2.l.6)))))
(assert (let ((a!1 (= (covered s11.2.l.6) (and true (not (uncovered_narrow s11.2.l.6))))))
  (=> |rule!s11:s11.2.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.l.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.l.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.l.7) (uncovered_narrow s11.2.l.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.l.7) (or false (uncovered_broad s11.2.l.7)))))
(assert (let ((a!1 (= (covered s11.2.l.7) (and true (not (uncovered_narrow s11.2.l.7))))))
  (=> |rule!s11:s11.2.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.l.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.l.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.l.8) (uncovered_narrow s11.2.l.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.l.8) (or false (uncovered_broad s11.2.l.8)))))
(assert (let ((a!1 (= (covered s11.2.l.8) (and true (not (uncovered_narrow s11.2.l.8))))))
  (=> |rule!s11:s11.2.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.l.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.l.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.l.9) (uncovered_narrow s11.2.l.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.l.9) (or false (uncovered_broad s11.2.l.9)))))
(assert (let ((a!1 (= (covered s11.2.l.9) (and true (not (uncovered_narrow s11.2.l.9))))))
  (=> |rule!s11:s11.2.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.m.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.m.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.m.1) (uncovered_narrow s11.2.m.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.m.1) (or false (uncovered_broad s11.2.m.1)))))
(assert (let ((a!1 (= (covered s11.2.m.1) (and true (not (uncovered_narrow s11.2.m.1))))))
  (=> |rule!s11:s11.2.m| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.m.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.m.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.m.2) (uncovered_narrow s11.2.m.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.m.2) (or false (uncovered_broad s11.2.m.2)))))
(assert (let ((a!1 (= (covered s11.2.m.2) (and true (not (uncovered_narrow s11.2.m.2))))))
  (=> |rule!s11:s11.2.m| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.m.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.m.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.m.3) (uncovered_narrow s11.2.m.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.m.3) (or false (uncovered_broad s11.2.m.3)))))
(assert (let ((a!1 (= (covered s11.2.m.3) (and true (not (uncovered_narrow s11.2.m.3))))))
  (=> |rule!s11:s11.2.m| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.m.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.m.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.m.4) (uncovered_narrow s11.2.m.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.m.4) (or false (uncovered_broad s11.2.m.4)))))
(assert (let ((a!1 (= (covered s11.2.m.4) (and true (not (uncovered_narrow s11.2.m.4))))))
  (=> |rule!s11:s11.2.m| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.m.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.m.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.m.5) (uncovered_narrow s11.2.m.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.m.5) (or false (uncovered_broad s11.2.m.5)))))
(assert (let ((a!1 (= (covered s11.2.m.5) (and true (not (uncovered_narrow s11.2.m.5))))))
  (=> |rule!s11:s11.2.m| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.m.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.m.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.m.6) (uncovered_narrow s11.2.m.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.m.6) (or false (uncovered_broad s11.2.m.6)))))
(assert (let ((a!1 (= (covered s11.2.m.6) (and true (not (uncovered_narrow s11.2.m.6))))))
  (=> |rule!s11:s11.2.m| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.m.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.m.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.m.7) (uncovered_narrow s11.2.m.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.m.7) (or false (uncovered_broad s11.2.m.7)))))
(assert (let ((a!1 (= (covered s11.2.m.7) (and true (not (uncovered_narrow s11.2.m.7))))))
  (=> |rule!s11:s11.2.m| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.n.1) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.n.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.n.1) (uncovered_narrow s11.2.n.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.n.1) (or true (uncovered_broad s11.2.n.1)))))
(assert (let ((a!1 (= (covered s11.2.n.1) (and true (not (uncovered_narrow s11.2.n.1))))))
  (=> |rule!s11:s11.2.n| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.n.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.n.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.n.2) (uncovered_narrow s11.2.n.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.n.2) (or false (uncovered_broad s11.2.n.2)))))
(assert (let ((a!1 (= (covered s11.2.n.2) (and true (not (uncovered_narrow s11.2.n.2))))))
  (=> |rule!s11:s11.2.n| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.n.3) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.n.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.n.3) (uncovered_narrow s11.2.n.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.n.3) (or true (uncovered_broad s11.2.n.3)))))
(assert (let ((a!1 (= (covered s11.2.n.3) (and true (not (uncovered_narrow s11.2.n.3))))))
  (=> |rule!s11:s11.2.n| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.n.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.n.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.n.4) (uncovered_narrow s11.2.n.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.n.4) (or false (uncovered_broad s11.2.n.4)))))
(assert (let ((a!1 (= (covered s11.2.n.4) (and true (not (uncovered_narrow s11.2.n.4))))))
  (=> |rule!s11:s11.2.n| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.n.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.n.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.n.5) (uncovered_narrow s11.2.n.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.n.5) (or false (uncovered_broad s11.2.n.5)))))
(assert (let ((a!1 (= (covered s11.2.n.5) (and true (not (uncovered_narrow s11.2.n.5))))))
  (=> |rule!s11:s11.2.n| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.n.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.n.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.n.6) (uncovered_narrow s11.2.n.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.n.6) (or false (uncovered_broad s11.2.n.6)))))
(assert (let ((a!1 (= (covered s11.2.n.6) (and true (not (uncovered_narrow s11.2.n.6))))))
  (=> |rule!s11:s11.2.n| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.1) (uncovered_narrow s11.2.o.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.1) (or false (uncovered_broad s11.2.o.1)))))
(assert (let ((a!1 (= (covered s11.2.o.1) (and true (not (uncovered_narrow s11.2.o.1))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.2) (uncovered_narrow s11.2.o.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.2) (or false (uncovered_broad s11.2.o.2)))))
(assert (let ((a!1 (= (covered s11.2.o.2) (and true (not (uncovered_narrow s11.2.o.2))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.3) (uncovered_narrow s11.2.o.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.3) (or false (uncovered_broad s11.2.o.3)))))
(assert (let ((a!1 (= (covered s11.2.o.3) (and true (not (uncovered_narrow s11.2.o.3))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.4) (uncovered_narrow s11.2.o.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.4) (or false (uncovered_broad s11.2.o.4)))))
(assert (let ((a!1 (= (covered s11.2.o.4) (and true (not (uncovered_narrow s11.2.o.4))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.5) (uncovered_narrow s11.2.o.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.5) (or false (uncovered_broad s11.2.o.5)))))
(assert (let ((a!1 (= (covered s11.2.o.5) (and true (not (uncovered_narrow s11.2.o.5))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.6) (uncovered_narrow s11.2.o.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.6) (or false (uncovered_broad s11.2.o.6)))))
(assert (let ((a!1 (= (covered s11.2.o.6) (and true (not (uncovered_narrow s11.2.o.6))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.7) (uncovered_narrow s11.2.o.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.7) (or false (uncovered_broad s11.2.o.7)))))
(assert (let ((a!1 (= (covered s11.2.o.7) (and true (not (uncovered_narrow s11.2.o.7))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.8) (uncovered_narrow s11.2.o.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.8) (or false (uncovered_broad s11.2.o.8)))))
(assert (let ((a!1 (= (covered s11.2.o.8) (and true (not (uncovered_narrow s11.2.o.8))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.9) (uncovered_narrow s11.2.o.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.9) (or false (uncovered_broad s11.2.o.9)))))
(assert (let ((a!1 (= (covered s11.2.o.9) (and true (not (uncovered_narrow s11.2.o.9))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.10) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.10) (uncovered_narrow s11.2.o.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.10) (or false (uncovered_broad s11.2.o.10)))))
(assert (let ((a!1 (= (covered s11.2.o.10)
              (and true (not (uncovered_narrow s11.2.o.10))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.11) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.11))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.11) (uncovered_narrow s11.2.o.11))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.11) (or false (uncovered_broad s11.2.o.11)))))
(assert (let ((a!1 (= (covered s11.2.o.11)
              (and true (not (uncovered_narrow s11.2.o.11))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.12) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.12))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.12) (uncovered_narrow s11.2.o.12))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.12) (or false (uncovered_broad s11.2.o.12)))))
(assert (let ((a!1 (= (covered s11.2.o.12)
              (and true (not (uncovered_narrow s11.2.o.12))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.o.13) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.o.13))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.o.13) (uncovered_narrow s11.2.o.13))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.o.13) (or false (uncovered_broad s11.2.o.13)))))
(assert (let ((a!1 (= (covered s11.2.o.13)
              (and true (not (uncovered_narrow s11.2.o.13))))))
  (=> |rule!s11:s11.2.o| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.p.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.p.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.p.1) (uncovered_narrow s11.2.p.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.p.1) (or false (uncovered_broad s11.2.p.1)))))
(assert (let ((a!1 (= (covered s11.2.p.1) (and true (not (uncovered_narrow s11.2.p.1))))))
  (=> |rule!s11:s11.2.p| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.p.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.p.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.p.2) (uncovered_narrow s11.2.p.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.p.2) (or false (uncovered_broad s11.2.p.2)))))
(assert (let ((a!1 (= (covered s11.2.p.2) (and true (not (uncovered_narrow s11.2.p.2))))))
  (=> |rule!s11:s11.2.p| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.p.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.p.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.p.3) (uncovered_narrow s11.2.p.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.p.3) (or false (uncovered_broad s11.2.p.3)))))
(assert (let ((a!1 (= (covered s11.2.p.3) (and true (not (uncovered_narrow s11.2.p.3))))))
  (=> |rule!s11:s11.2.p| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.p.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.p.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.p.4) (uncovered_narrow s11.2.p.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.p.4) (or false (uncovered_broad s11.2.p.4)))))
(assert (let ((a!1 (= (covered s11.2.p.4) (and true (not (uncovered_narrow s11.2.p.4))))))
  (=> |rule!s11:s11.2.p| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.p.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.p.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.p.5) (uncovered_narrow s11.2.p.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.p.5) (or false (uncovered_broad s11.2.p.5)))))
(assert (let ((a!1 (= (covered s11.2.p.5) (and true (not (uncovered_narrow s11.2.p.5))))))
  (=> |rule!s11:s11.2.p| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.p.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.p.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.p.6) (uncovered_narrow s11.2.p.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.p.6) (or false (uncovered_broad s11.2.p.6)))))
(assert (let ((a!1 (= (covered s11.2.p.6) (and true (not (uncovered_narrow s11.2.p.6))))))
  (=> |rule!s11:s11.2.p| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.q.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.q.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.q.1) (uncovered_narrow s11.2.q.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.q.1) (or false (uncovered_broad s11.2.q.1)))))
(assert (let ((a!1 (= (covered s11.2.q.1) (and true (not (uncovered_narrow s11.2.q.1))))))
  (=> |rule!s11:s11.2.q| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.q.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.q.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.q.2) (uncovered_narrow s11.2.q.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.q.2) (or false (uncovered_broad s11.2.q.2)))))
(assert (let ((a!1 (= (covered s11.2.q.2) (and true (not (uncovered_narrow s11.2.q.2))))))
  (=> |rule!s11:s11.2.q| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.q.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.q.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.q.3) (uncovered_narrow s11.2.q.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.q.3) (or false (uncovered_broad s11.2.q.3)))))
(assert (let ((a!1 (= (covered s11.2.q.3) (and true (not (uncovered_narrow s11.2.q.3))))))
  (=> |rule!s11:s11.2.q| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.q.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.q.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.q.4) (uncovered_narrow s11.2.q.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.q.4) (or false (uncovered_broad s11.2.q.4)))))
(assert (let ((a!1 (= (covered s11.2.q.4) (and true (not (uncovered_narrow s11.2.q.4))))))
  (=> |rule!s11:s11.2.q| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.q.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.q.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.q.5) (uncovered_narrow s11.2.q.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.q.5) (or true (uncovered_broad s11.2.q.5)))))
(assert (let ((a!1 (= (covered s11.2.q.5) (and true (not (uncovered_narrow s11.2.q.5))))))
  (=> |rule!s11:s11.2.q| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.q.6) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.q.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.q.6) (uncovered_narrow s11.2.q.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.q.6) (or true (uncovered_broad s11.2.q.6)))))
(assert (let ((a!1 (= (covered s11.2.q.6) (and true (not (uncovered_narrow s11.2.q.6))))))
  (=> |rule!s11:s11.2.q| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.q.7) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.q.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.q.7) (uncovered_narrow s11.2.q.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.q.7) (or true (uncovered_broad s11.2.q.7)))))
(assert (let ((a!1 (= (covered s11.2.q.7) (and true (not (uncovered_narrow s11.2.q.7))))))
  (=> |rule!s11:s11.2.q| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.q.8) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.q.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.q.8) (uncovered_narrow s11.2.q.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.q.8) (or true (uncovered_broad s11.2.q.8)))))
(assert (let ((a!1 (= (covered s11.2.q.8) (and true (not (uncovered_narrow s11.2.q.8))))))
  (=> |rule!s11:s11.2.q| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.q.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.q.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.q.9) (uncovered_narrow s11.2.q.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.q.9) (or false (uncovered_broad s11.2.q.9)))))
(assert (let ((a!1 (= (covered s11.2.q.9) (and true (not (uncovered_narrow s11.2.q.9))))))
  (=> |rule!s11:s11.2.q| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.1) (uncovered_narrow s11.2.r.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.1) (or false (uncovered_broad s11.2.r.1)))))
(assert (let ((a!1 (= (covered s11.2.r.1) (and true (not (uncovered_narrow s11.2.r.1))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.2) (uncovered_narrow s11.2.r.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.2) (or false (uncovered_broad s11.2.r.2)))))
(assert (let ((a!1 (= (covered s11.2.r.2) (and true (not (uncovered_narrow s11.2.r.2))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.3) (uncovered_narrow s11.2.r.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.3) (or false (uncovered_broad s11.2.r.3)))))
(assert (let ((a!1 (= (covered s11.2.r.3) (and true (not (uncovered_narrow s11.2.r.3))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.4) (uncovered_narrow s11.2.r.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.4) (or false (uncovered_broad s11.2.r.4)))))
(assert (let ((a!1 (= (covered s11.2.r.4) (and true (not (uncovered_narrow s11.2.r.4))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.5) (uncovered_narrow s11.2.r.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.5) (or false (uncovered_broad s11.2.r.5)))))
(assert (let ((a!1 (= (covered s11.2.r.5) (and true (not (uncovered_narrow s11.2.r.5))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.6) (uncovered_narrow s11.2.r.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.6) (or false (uncovered_broad s11.2.r.6)))))
(assert (let ((a!1 (= (covered s11.2.r.6) (and true (not (uncovered_narrow s11.2.r.6))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.7) (uncovered_narrow s11.2.r.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.7) (or false (uncovered_broad s11.2.r.7)))))
(assert (let ((a!1 (= (covered s11.2.r.7) (and true (not (uncovered_narrow s11.2.r.7))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.8) (uncovered_narrow s11.2.r.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.8) (or false (uncovered_broad s11.2.r.8)))))
(assert (let ((a!1 (= (covered s11.2.r.8) (and true (not (uncovered_narrow s11.2.r.8))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.9) (uncovered_narrow s11.2.r.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.9) (or false (uncovered_broad s11.2.r.9)))))
(assert (let ((a!1 (= (covered s11.2.r.9) (and true (not (uncovered_narrow s11.2.r.9))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.r.10) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.r.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.r.10) (uncovered_narrow s11.2.r.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.r.10) (or false (uncovered_broad s11.2.r.10)))))
(assert (let ((a!1 (= (covered s11.2.r.10)
              (and true (not (uncovered_narrow s11.2.r.10))))))
  (=> |rule!s11:s11.2.r| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.s.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.s.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.s.1) (uncovered_narrow s11.2.s.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.s.1) (or false (uncovered_broad s11.2.s.1)))))
(assert (let ((a!1 (= (covered s11.2.s.1) (and true (not (uncovered_narrow s11.2.s.1))))))
  (=> |rule!s11:s11.2.s| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.s.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.s.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.s.2) (uncovered_narrow s11.2.s.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.s.2) (or false (uncovered_broad s11.2.s.2)))))
(assert (let ((a!1 (= (covered s11.2.s.2) (and true (not (uncovered_narrow s11.2.s.2))))))
  (=> |rule!s11:s11.2.s| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.s.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.s.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.s.3) (uncovered_narrow s11.2.s.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.s.3) (or false (uncovered_broad s11.2.s.3)))))
(assert (let ((a!1 (= (covered s11.2.s.3) (and true (not (uncovered_narrow s11.2.s.3))))))
  (=> |rule!s11:s11.2.s| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.s.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.s.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.s.4) (uncovered_narrow s11.2.s.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.s.4) (or false (uncovered_broad s11.2.s.4)))))
(assert (let ((a!1 (= (covered s11.2.s.4) (and true (not (uncovered_narrow s11.2.s.4))))))
  (=> |rule!s11:s11.2.s| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.s.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.s.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.s.5) (uncovered_narrow s11.2.s.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.s.5) (or false (uncovered_broad s11.2.s.5)))))
(assert (let ((a!1 (= (covered s11.2.s.5) (and true (not (uncovered_narrow s11.2.s.5))))))
  (=> |rule!s11:s11.2.s| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.s.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.s.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.s.6) (uncovered_narrow s11.2.s.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.s.6) (or false (uncovered_broad s11.2.s.6)))))
(assert (let ((a!1 (= (covered s11.2.s.6) (and true (not (uncovered_narrow s11.2.s.6))))))
  (=> |rule!s11:s11.2.s| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.s.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.s.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.s.7) (uncovered_narrow s11.2.s.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.s.7) (or false (uncovered_broad s11.2.s.7)))))
(assert (let ((a!1 (= (covered s11.2.s.7) (and true (not (uncovered_narrow s11.2.s.7))))))
  (=> |rule!s11:s11.2.s| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.1) (uncovered_narrow s11.2.t.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.1) (or false (uncovered_broad s11.2.t.1)))))
(assert (let ((a!1 (= (covered s11.2.t.1) (and true (not (uncovered_narrow s11.2.t.1))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.2) (uncovered_narrow s11.2.t.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.2) (or false (uncovered_broad s11.2.t.2)))))
(assert (let ((a!1 (= (covered s11.2.t.2) (and true (not (uncovered_narrow s11.2.t.2))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.3) (uncovered_narrow s11.2.t.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.3) (or false (uncovered_broad s11.2.t.3)))))
(assert (let ((a!1 (= (covered s11.2.t.3) (and true (not (uncovered_narrow s11.2.t.3))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.4) (uncovered_narrow s11.2.t.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.4) (or false (uncovered_broad s11.2.t.4)))))
(assert (let ((a!1 (= (covered s11.2.t.4) (and true (not (uncovered_narrow s11.2.t.4))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.5) (uncovered_narrow s11.2.t.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.5) (or false (uncovered_broad s11.2.t.5)))))
(assert (let ((a!1 (= (covered s11.2.t.5) (and true (not (uncovered_narrow s11.2.t.5))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.6) (uncovered_narrow s11.2.t.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.6) (or false (uncovered_broad s11.2.t.6)))))
(assert (let ((a!1 (= (covered s11.2.t.6) (and true (not (uncovered_narrow s11.2.t.6))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.7) (uncovered_narrow s11.2.t.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.7) (or false (uncovered_broad s11.2.t.7)))))
(assert (let ((a!1 (= (covered s11.2.t.7) (and true (not (uncovered_narrow s11.2.t.7))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.8) (uncovered_narrow s11.2.t.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.8) (or false (uncovered_broad s11.2.t.8)))))
(assert (let ((a!1 (= (covered s11.2.t.8) (and true (not (uncovered_narrow s11.2.t.8))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.9) (uncovered_narrow s11.2.t.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.9) (or false (uncovered_broad s11.2.t.9)))))
(assert (let ((a!1 (= (covered s11.2.t.9) (and true (not (uncovered_narrow s11.2.t.9))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.10) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.10) (uncovered_narrow s11.2.t.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.10) (or false (uncovered_broad s11.2.t.10)))))
(assert (let ((a!1 (= (covered s11.2.t.10)
              (and true (not (uncovered_narrow s11.2.t.10))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.11) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.11))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.11) (uncovered_narrow s11.2.t.11))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.11) (or false (uncovered_broad s11.2.t.11)))))
(assert (let ((a!1 (= (covered s11.2.t.11)
              (and true (not (uncovered_narrow s11.2.t.11))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.11a) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.11a))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.11a) (uncovered_narrow s11.2.t.11a))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.11a) (or false (uncovered_broad s11.2.t.11a)))))
(assert (let ((a!1 (= (covered s11.2.t.11a)
              (and true (not (uncovered_narrow s11.2.t.11a))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.t.12) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.t.12))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.t.12) (uncovered_narrow s11.2.t.12))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.t.12) (or false (uncovered_broad s11.2.t.12)))))
(assert (let ((a!1 (= (covered s11.2.t.12)
              (and true (not (uncovered_narrow s11.2.t.12))))))
  (=> |rule!s11:s11.2.t| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.u.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.u.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.u.1) (uncovered_narrow s11.2.u.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.u.1) (or false (uncovered_broad s11.2.u.1)))))
(assert (let ((a!1 (= (covered s11.2.u.1) (and true (not (uncovered_narrow s11.2.u.1))))))
  (=> |rule!s11:s11.2.u| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.u.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.u.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.u.2) (uncovered_narrow s11.2.u.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.u.2) (or false (uncovered_broad s11.2.u.2)))))
(assert (let ((a!1 (= (covered s11.2.u.2) (and true (not (uncovered_narrow s11.2.u.2))))))
  (=> |rule!s11:s11.2.u| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.u.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.u.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.u.3) (uncovered_narrow s11.2.u.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.u.3) (or false (uncovered_broad s11.2.u.3)))))
(assert (let ((a!1 (= (covered s11.2.u.3) (and true (not (uncovered_narrow s11.2.u.3))))))
  (=> |rule!s11:s11.2.u| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.u.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.u.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.u.4) (uncovered_narrow s11.2.u.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.u.4) (or false (uncovered_broad s11.2.u.4)))))
(assert (let ((a!1 (= (covered s11.2.u.4) (and true (not (uncovered_narrow s11.2.u.4))))))
  (=> |rule!s11:s11.2.u| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.u.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.u.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.u.5) (uncovered_narrow s11.2.u.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.u.5) (or false (uncovered_broad s11.2.u.5)))))
(assert (let ((a!1 (= (covered s11.2.u.5) (and true (not (uncovered_narrow s11.2.u.5))))))
  (=> |rule!s11:s11.2.u| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.u.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.u.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.u.6) (uncovered_narrow s11.2.u.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.u.6) (or false (uncovered_broad s11.2.u.6)))))
(assert (let ((a!1 (= (covered s11.2.u.6) (and true (not (uncovered_narrow s11.2.u.6))))))
  (=> |rule!s11:s11.2.u| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.u.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.u.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.u.7) (uncovered_narrow s11.2.u.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.u.7) (or false (uncovered_broad s11.2.u.7)))))
(assert (let ((a!1 (= (covered s11.2.u.7) (and true (not (uncovered_narrow s11.2.u.7))))))
  (=> |rule!s11:s11.2.u| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.u.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.2.u.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.u.8) (uncovered_narrow s11.2.u.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.u.8) (or true (uncovered_broad s11.2.u.8)))))
(assert (let ((a!1 (= (covered s11.2.u.8) (and true (not (uncovered_narrow s11.2.u.8))))))
  (=> |rule!s11:s11.2.u| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.v.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.v.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.v.1) (uncovered_narrow s11.2.v.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.v.1) (or false (uncovered_broad s11.2.v.1)))))
(assert (let ((a!1 (= (covered s11.2.v.1) (and true (not (uncovered_narrow s11.2.v.1))))))
  (=> |rule!s11:s11.2.v| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.v.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.v.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.v.2) (uncovered_narrow s11.2.v.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.v.2) (or false (uncovered_broad s11.2.v.2)))))
(assert (let ((a!1 (= (covered s11.2.v.2) (and true (not (uncovered_narrow s11.2.v.2))))))
  (=> |rule!s11:s11.2.v| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.v.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.v.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.v.3) (uncovered_narrow s11.2.v.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.v.3) (or false (uncovered_broad s11.2.v.3)))))
(assert (let ((a!1 (= (covered s11.2.v.3) (and true (not (uncovered_narrow s11.2.v.3))))))
  (=> |rule!s11:s11.2.v| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.v.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.v.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.v.4) (uncovered_narrow s11.2.v.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.v.4) (or false (uncovered_broad s11.2.v.4)))))
(assert (let ((a!1 (= (covered s11.2.v.4) (and true (not (uncovered_narrow s11.2.v.4))))))
  (=> |rule!s11:s11.2.v| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.2.v.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.2.v.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.2.v.5) (uncovered_narrow s11.2.v.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.2.v.5) (or false (uncovered_broad s11.2.v.5)))))
(assert (let ((a!1 (= (covered s11.2.v.5) (and true (not (uncovered_narrow s11.2.v.5))))))
  (=> |rule!s11:s11.2.v| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.a.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.a.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.a.1) (uncovered_narrow s11.4.a.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.a.1) (or false (uncovered_broad s11.4.a.1)))))
(assert (let ((a!1 (= (covered s11.4.a.1) (and true (not (uncovered_narrow s11.4.a.1))))))
  (=> |rule!s11:s11.4.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.a.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.a.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.a.2) (uncovered_narrow s11.4.a.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.a.2) (or false (uncovered_broad s11.4.a.2)))))
(assert (let ((a!1 (= (covered s11.4.a.2) (and true (not (uncovered_narrow s11.4.a.2))))))
  (=> |rule!s11:s11.4.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.a.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.a.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.a.3) (uncovered_narrow s11.4.a.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.a.3) (or false (uncovered_broad s11.4.a.3)))))
(assert (let ((a!1 (= (covered s11.4.a.3) (and true (not (uncovered_narrow s11.4.a.3))))))
  (=> |rule!s11:s11.4.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.a.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.a.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.a.4) (uncovered_narrow s11.4.a.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.a.4) (or false (uncovered_broad s11.4.a.4)))))
(assert (let ((a!1 (= (covered s11.4.a.4) (and true (not (uncovered_narrow s11.4.a.4))))))
  (=> |rule!s11:s11.4.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.a.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.a.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.a.5) (uncovered_narrow s11.4.a.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.a.5) (or false (uncovered_broad s11.4.a.5)))))
(assert (let ((a!1 (= (covered s11.4.a.5) (and true (not (uncovered_narrow s11.4.a.5))))))
  (=> |rule!s11:s11.4.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.a.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.a.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.a.6) (uncovered_narrow s11.4.a.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.a.6) (or false (uncovered_broad s11.4.a.6)))))
(assert (let ((a!1 (= (covered s11.4.a.6) (and true (not (uncovered_narrow s11.4.a.6))))))
  (=> |rule!s11:s11.4.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.1) (uncovered_narrow s11.4.b.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.1) (or false (uncovered_broad s11.4.b.1)))))
(assert (let ((a!1 (= (covered s11.4.b.1) (and true (not (uncovered_narrow s11.4.b.1))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.2) (uncovered_narrow s11.4.b.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.2) (or false (uncovered_broad s11.4.b.2)))))
(assert (let ((a!1 (= (covered s11.4.b.2) (and true (not (uncovered_narrow s11.4.b.2))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.3) (uncovered_narrow s11.4.b.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.3) (or false (uncovered_broad s11.4.b.3)))))
(assert (let ((a!1 (= (covered s11.4.b.3) (and true (not (uncovered_narrow s11.4.b.3))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.4) (uncovered_narrow s11.4.b.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.4) (or false (uncovered_broad s11.4.b.4)))))
(assert (let ((a!1 (= (covered s11.4.b.4) (and true (not (uncovered_narrow s11.4.b.4))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.5) (uncovered_narrow s11.4.b.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.5) (or false (uncovered_broad s11.4.b.5)))))
(assert (let ((a!1 (= (covered s11.4.b.5) (and true (not (uncovered_narrow s11.4.b.5))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.6) (uncovered_narrow s11.4.b.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.6) (or false (uncovered_broad s11.4.b.6)))))
(assert (let ((a!1 (= (covered s11.4.b.6) (and true (not (uncovered_narrow s11.4.b.6))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.7) (uncovered_narrow s11.4.b.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.7) (or false (uncovered_broad s11.4.b.7)))))
(assert (let ((a!1 (= (covered s11.4.b.7) (and true (not (uncovered_narrow s11.4.b.7))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.8) (uncovered_narrow s11.4.b.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.8) (or false (uncovered_broad s11.4.b.8)))))
(assert (let ((a!1 (= (covered s11.4.b.8) (and true (not (uncovered_narrow s11.4.b.8))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.9) (uncovered_narrow s11.4.b.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.9) (or false (uncovered_broad s11.4.b.9)))))
(assert (let ((a!1 (= (covered s11.4.b.9) (and true (not (uncovered_narrow s11.4.b.9))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.10) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.10) (uncovered_narrow s11.4.b.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.10) (or false (uncovered_broad s11.4.b.10)))))
(assert (let ((a!1 (= (covered s11.4.b.10)
              (and true (not (uncovered_narrow s11.4.b.10))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.11) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.11))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.11) (uncovered_narrow s11.4.b.11))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.11) (or false (uncovered_broad s11.4.b.11)))))
(assert (let ((a!1 (= (covered s11.4.b.11)
              (and true (not (uncovered_narrow s11.4.b.11))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.12) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.12))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.12) (uncovered_narrow s11.4.b.12))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.12) (or false (uncovered_broad s11.4.b.12)))))
(assert (let ((a!1 (= (covered s11.4.b.12)
              (and true (not (uncovered_narrow s11.4.b.12))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.13) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.13))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.13) (uncovered_narrow s11.4.b.13))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.13) (or false (uncovered_broad s11.4.b.13)))))
(assert (let ((a!1 (= (covered s11.4.b.13)
              (and true (not (uncovered_narrow s11.4.b.13))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.14) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.14))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.14) (uncovered_narrow s11.4.b.14))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.14) (or false (uncovered_broad s11.4.b.14)))))
(assert (let ((a!1 (= (covered s11.4.b.14)
              (and true (not (uncovered_narrow s11.4.b.14))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.15) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.15))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.15) (uncovered_narrow s11.4.b.15))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.15) (or false (uncovered_broad s11.4.b.15)))))
(assert (let ((a!1 (= (covered s11.4.b.15)
              (and true (not (uncovered_narrow s11.4.b.15))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.16) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.16))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.16) (uncovered_narrow s11.4.b.16))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.16) (or false (uncovered_broad s11.4.b.16)))))
(assert (let ((a!1 (= (covered s11.4.b.16)
              (and true (not (uncovered_narrow s11.4.b.16))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.b.17) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.b.17))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.b.17) (uncovered_narrow s11.4.b.17))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.b.17) (or false (uncovered_broad s11.4.b.17)))))
(assert (let ((a!1 (= (covered s11.4.b.17)
              (and true (not (uncovered_narrow s11.4.b.17))))))
  (=> |rule!s11:s11.4.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.c.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.c.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.c.1) (uncovered_narrow s11.4.c.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.c.1) (or false (uncovered_broad s11.4.c.1)))))
(assert (let ((a!1 (= (covered s11.4.c.1) (and true (not (uncovered_narrow s11.4.c.1))))))
  (=> |rule!s11:s11.4.c| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.c.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.c.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.c.2) (uncovered_narrow s11.4.c.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.c.2) (or false (uncovered_broad s11.4.c.2)))))
(assert (let ((a!1 (= (covered s11.4.c.2) (and true (not (uncovered_narrow s11.4.c.2))))))
  (=> |rule!s11:s11.4.c| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.c.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.c.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.c.3) (uncovered_narrow s11.4.c.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.c.3) (or false (uncovered_broad s11.4.c.3)))))
(assert (let ((a!1 (= (covered s11.4.c.3) (and true (not (uncovered_narrow s11.4.c.3))))))
  (=> |rule!s11:s11.4.c| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.d.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.d.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.d.1) (uncovered_narrow s11.4.d.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.d.1) (or false (uncovered_broad s11.4.d.1)))))
(assert (let ((a!1 (= (covered s11.4.d.1) (and true (not (uncovered_narrow s11.4.d.1))))))
  (=> |rule!s11:s11.4.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.d.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.d.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.d.2) (uncovered_narrow s11.4.d.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.d.2) (or false (uncovered_broad s11.4.d.2)))))
(assert (let ((a!1 (= (covered s11.4.d.2) (and true (not (uncovered_narrow s11.4.d.2))))))
  (=> |rule!s11:s11.4.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.d.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.d.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.d.3) (uncovered_narrow s11.4.d.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.d.3) (or false (uncovered_broad s11.4.d.3)))))
(assert (let ((a!1 (= (covered s11.4.d.3) (and true (not (uncovered_narrow s11.4.d.3))))))
  (=> |rule!s11:s11.4.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.d.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.d.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.d.4) (uncovered_narrow s11.4.d.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.d.4) (or false (uncovered_broad s11.4.d.4)))))
(assert (let ((a!1 (= (covered s11.4.d.4) (and true (not (uncovered_narrow s11.4.d.4))))))
  (=> |rule!s11:s11.4.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.d.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.d.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.d.5) (uncovered_narrow s11.4.d.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.d.5) (or false (uncovered_broad s11.4.d.5)))))
(assert (let ((a!1 (= (covered s11.4.d.5) (and true (not (uncovered_narrow s11.4.d.5))))))
  (=> |rule!s11:s11.4.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.1) (uncovered_narrow s11.4.e.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.1) (or false (uncovered_broad s11.4.e.1)))))
(assert (let ((a!1 (= (covered s11.4.e.1) (and true (not (uncovered_narrow s11.4.e.1))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.2) (uncovered_narrow s11.4.e.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.2) (or false (uncovered_broad s11.4.e.2)))))
(assert (let ((a!1 (= (covered s11.4.e.2) (and true (not (uncovered_narrow s11.4.e.2))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.3) (uncovered_narrow s11.4.e.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.3) (or false (uncovered_broad s11.4.e.3)))))
(assert (let ((a!1 (= (covered s11.4.e.3) (and true (not (uncovered_narrow s11.4.e.3))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.4) (uncovered_narrow s11.4.e.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.4) (or false (uncovered_broad s11.4.e.4)))))
(assert (let ((a!1 (= (covered s11.4.e.4) (and true (not (uncovered_narrow s11.4.e.4))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.5) (uncovered_narrow s11.4.e.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.5) (or false (uncovered_broad s11.4.e.5)))))
(assert (let ((a!1 (= (covered s11.4.e.5) (and true (not (uncovered_narrow s11.4.e.5))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.6) (uncovered_narrow s11.4.e.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.6) (or false (uncovered_broad s11.4.e.6)))))
(assert (let ((a!1 (= (covered s11.4.e.6) (and true (not (uncovered_narrow s11.4.e.6))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.7) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.7))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.7) (uncovered_narrow s11.4.e.7))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.7) (or false (uncovered_broad s11.4.e.7)))))
(assert (let ((a!1 (= (covered s11.4.e.7) (and true (not (uncovered_narrow s11.4.e.7))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.8) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.8))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.8) (uncovered_narrow s11.4.e.8))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.8) (or false (uncovered_broad s11.4.e.8)))))
(assert (let ((a!1 (= (covered s11.4.e.8) (and true (not (uncovered_narrow s11.4.e.8))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.9) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.9))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.9) (uncovered_narrow s11.4.e.9))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.9) (or false (uncovered_broad s11.4.e.9)))))
(assert (let ((a!1 (= (covered s11.4.e.9) (and true (not (uncovered_narrow s11.4.e.9))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.10) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.10))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.10) (uncovered_narrow s11.4.e.10))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.10) (or false (uncovered_broad s11.4.e.10)))))
(assert (let ((a!1 (= (covered s11.4.e.10)
              (and true (not (uncovered_narrow s11.4.e.10))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.11) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.11))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.11) (uncovered_narrow s11.4.e.11))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.11) (or false (uncovered_broad s11.4.e.11)))))
(assert (let ((a!1 (= (covered s11.4.e.11)
              (and true (not (uncovered_narrow s11.4.e.11))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.12) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.12))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.12) (uncovered_narrow s11.4.e.12))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.12) (or false (uncovered_broad s11.4.e.12)))))
(assert (let ((a!1 (= (covered s11.4.e.12)
              (and true (not (uncovered_narrow s11.4.e.12))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.13) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.13))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.13) (uncovered_narrow s11.4.e.13))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.13) (or false (uncovered_broad s11.4.e.13)))))
(assert (let ((a!1 (= (covered s11.4.e.13)
              (and true (not (uncovered_narrow s11.4.e.13))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.14) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.14))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.14) (uncovered_narrow s11.4.e.14))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.14) (or false (uncovered_broad s11.4.e.14)))))
(assert (let ((a!1 (= (covered s11.4.e.14)
              (and true (not (uncovered_narrow s11.4.e.14))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.15) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.15))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.15) (uncovered_narrow s11.4.e.15))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.15) (or false (uncovered_broad s11.4.e.15)))))
(assert (let ((a!1 (= (covered s11.4.e.15)
              (and true (not (uncovered_narrow s11.4.e.15))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.16) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.16))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.16) (uncovered_narrow s11.4.e.16))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.16) (or false (uncovered_broad s11.4.e.16)))))
(assert (let ((a!1 (= (covered s11.4.e.16)
              (and true (not (uncovered_narrow s11.4.e.16))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.17) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.17))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.17) (uncovered_narrow s11.4.e.17))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.17) (or false (uncovered_broad s11.4.e.17)))))
(assert (let ((a!1 (= (covered s11.4.e.17)
              (and true (not (uncovered_narrow s11.4.e.17))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.18) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.18))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.18) (uncovered_narrow s11.4.e.18))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.18) (or false (uncovered_broad s11.4.e.18)))))
(assert (let ((a!1 (= (covered s11.4.e.18)
              (and true (not (uncovered_narrow s11.4.e.18))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.19) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.19))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.19) (uncovered_narrow s11.4.e.19))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.19) (or false (uncovered_broad s11.4.e.19)))))
(assert (let ((a!1 (= (covered s11.4.e.19)
              (and true (not (uncovered_narrow s11.4.e.19))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.20) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.20))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.20) (uncovered_narrow s11.4.e.20))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.20) (or false (uncovered_broad s11.4.e.20)))))
(assert (let ((a!1 (= (covered s11.4.e.20)
              (and true (not (uncovered_narrow s11.4.e.20))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.21) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.21))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.21) (uncovered_narrow s11.4.e.21))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.21) (or false (uncovered_broad s11.4.e.21)))))
(assert (let ((a!1 (= (covered s11.4.e.21)
              (and true (not (uncovered_narrow s11.4.e.21))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.22) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.22))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.22) (uncovered_narrow s11.4.e.22))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.22) (or false (uncovered_broad s11.4.e.22)))))
(assert (let ((a!1 (= (covered s11.4.e.22)
              (and true (not (uncovered_narrow s11.4.e.22))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.23) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.23))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.23) (uncovered_narrow s11.4.e.23))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.23) (or false (uncovered_broad s11.4.e.23)))))
(assert (let ((a!1 (= (covered s11.4.e.23)
              (and true (not (uncovered_narrow s11.4.e.23))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.24) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.24))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.24) (uncovered_narrow s11.4.e.24))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.24) (or false (uncovered_broad s11.4.e.24)))))
(assert (let ((a!1 (= (covered s11.4.e.24)
              (and true (not (uncovered_narrow s11.4.e.24))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.25) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.25))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.25) (uncovered_narrow s11.4.e.25))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.25) (or false (uncovered_broad s11.4.e.25)))))
(assert (let ((a!1 (= (covered s11.4.e.25)
              (and true (not (uncovered_narrow s11.4.e.25))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.e.26) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.e.26))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.e.26) (uncovered_narrow s11.4.e.26))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.e.26) (or false (uncovered_broad s11.4.e.26)))))
(assert (let ((a!1 (= (covered s11.4.e.26)
              (and true (not (uncovered_narrow s11.4.e.26))))))
  (=> |rule!s11:s11.4.e| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.f.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.f.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.f.1) (uncovered_narrow s11.4.f.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.f.1) (or false (uncovered_broad s11.4.f.1)))))
(assert (let ((a!1 (= (covered s11.4.f.1) (and true (not (uncovered_narrow s11.4.f.1))))))
  (=> |rule!s11:s11.4.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.f.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.f.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.f.2) (uncovered_narrow s11.4.f.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.f.2) (or false (uncovered_broad s11.4.f.2)))))
(assert (let ((a!1 (= (covered s11.4.f.2) (and true (not (uncovered_narrow s11.4.f.2))))))
  (=> |rule!s11:s11.4.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.f.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.f.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.f.3) (uncovered_narrow s11.4.f.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.f.3) (or false (uncovered_broad s11.4.f.3)))))
(assert (let ((a!1 (= (covered s11.4.f.3) (and true (not (uncovered_narrow s11.4.f.3))))))
  (=> |rule!s11:s11.4.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.f.4) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.f.4))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.f.4) (uncovered_narrow s11.4.f.4))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.f.4) (or false (uncovered_broad s11.4.f.4)))))
(assert (let ((a!1 (= (covered s11.4.f.4) (and true (not (uncovered_narrow s11.4.f.4))))))
  (=> |rule!s11:s11.4.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.f.5) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.f.5))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.f.5) (uncovered_narrow s11.4.f.5))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.f.5) (or false (uncovered_broad s11.4.f.5)))))
(assert (let ((a!1 (= (covered s11.4.f.5) (and true (not (uncovered_narrow s11.4.f.5))))))
  (=> |rule!s11:s11.4.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.f.6) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.f.6))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.f.6) (uncovered_narrow s11.4.f.6))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.f.6) (or false (uncovered_broad s11.4.f.6)))))
(assert (let ((a!1 (= (covered s11.4.f.6) (and true (not (uncovered_narrow s11.4.f.6))))))
  (=> |rule!s11:s11.4.f| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.g.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.g.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.g.1) (uncovered_narrow s11.4.g.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.g.1) (or false (uncovered_broad s11.4.g.1)))))
(assert (let ((a!1 (= (covered s11.4.g.1) (and true (not (uncovered_narrow s11.4.g.1))))))
  (=> |rule!s11:s11.4.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.g.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.g.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.g.2) (uncovered_narrow s11.4.g.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.g.2) (or false (uncovered_broad s11.4.g.2)))))
(assert (let ((a!1 (= (covered s11.4.g.2) (and true (not (uncovered_narrow s11.4.g.2))))))
  (=> |rule!s11:s11.4.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.g.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.g.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.g.3) (uncovered_narrow s11.4.g.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.g.3) (or false (uncovered_broad s11.4.g.3)))))
(assert (let ((a!1 (= (covered s11.4.g.3) (and true (not (uncovered_narrow s11.4.g.3))))))
  (=> |rule!s11:s11.4.g| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.h) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.h))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.h) (uncovered_narrow s11.4.h))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.h) (or false (uncovered_broad s11.4.h)))))
(assert (let ((a!1 (= (covered s11.4.h) (and true (not (uncovered_narrow s11.4.h))))))
  (=> |rule!s11:s11.4.h| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.i.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.i.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.i.1) (uncovered_narrow s11.4.i.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.i.1) (or false (uncovered_broad s11.4.i.1)))))
(assert (let ((a!1 (= (covered s11.4.i.1) (and true (not (uncovered_narrow s11.4.i.1))))))
  (=> |rule!s11:s11.4.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.i.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.i.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.i.2) (uncovered_narrow s11.4.i.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.i.2) (or false (uncovered_broad s11.4.i.2)))))
(assert (let ((a!1 (= (covered s11.4.i.2) (and true (not (uncovered_narrow s11.4.i.2))))))
  (=> |rule!s11:s11.4.i| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.j.1) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.j.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.j.1) (uncovered_narrow s11.4.j.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.j.1) (or false (uncovered_broad s11.4.j.1)))))
(assert (let ((a!1 (= (covered s11.4.j.1) (and true (not (uncovered_narrow s11.4.j.1))))))
  (=> |rule!s11:s11.4.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.j.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.j.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.j.2) (uncovered_narrow s11.4.j.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.j.2) (or false (uncovered_broad s11.4.j.2)))))
(assert (let ((a!1 (= (covered s11.4.j.2) (and true (not (uncovered_narrow s11.4.j.2))))))
  (=> |rule!s11:s11.4.j| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.k.1) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.4.k.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.k.1) (uncovered_narrow s11.4.k.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.k.1) (or true (uncovered_broad s11.4.k.1)))))
(assert (let ((a!1 (= (covered s11.4.k.1) (and true (not (uncovered_narrow s11.4.k.1))))))
  (=> |rule!s11:s11.4.k| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.k.2) false)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.k.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.k.2) (uncovered_narrow s11.4.k.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.k.2) (or false (uncovered_broad s11.4.k.2)))))
(assert (let ((a!1 (= (covered s11.4.k.2) (and true (not (uncovered_narrow s11.4.k.2))))))
  (=> |rule!s11:s11.4.k| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.k.3) true)))
(assert (=> |rule!C3:reader-A-witness| (=> false (uncovered_narrow s11.4.k.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.k.3) (uncovered_narrow s11.4.k.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.k.3) (or false (uncovered_broad s11.4.k.3)))))
(assert (let ((a!1 (= (covered s11.4.k.3) (and true (not (uncovered_narrow s11.4.k.3))))))
  (=> |rule!s11:s11.4.k| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.l.1) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.4.l.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.l.1) (uncovered_narrow s11.4.l.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.l.1) (or true (uncovered_broad s11.4.l.1)))))
(assert (let ((a!1 (= (covered s11.4.l.1)
              (and false (not (uncovered_narrow s11.4.l.1))))))
  (=> |rule!s11:s11.4.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.4.l.2) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.4.l.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.4.l.2) (uncovered_narrow s11.4.l.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.4.l.2) (or true (uncovered_broad s11.4.l.2)))))
(assert (let ((a!1 (= (covered s11.4.l.2)
              (and false (not (uncovered_narrow s11.4.l.2))))))
  (=> |rule!s11:s11.4.l| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.5.a.1) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.5.a.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.5.a.1) (uncovered_narrow s11.5.a.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.5.a.1) (or true (uncovered_broad s11.5.a.1)))))
(assert (let ((a!1 (= (covered s11.5.a.1)
              (and false (not (uncovered_narrow s11.5.a.1))))))
  (=> |rule!s11:s11.5.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.5.a.2) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.5.a.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.5.a.2) (uncovered_narrow s11.5.a.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.5.a.2) (or true (uncovered_broad s11.5.a.2)))))
(assert (let ((a!1 (= (covered s11.5.a.2)
              (and false (not (uncovered_narrow s11.5.a.2))))))
  (=> |rule!s11:s11.5.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.5.a.3) false)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.5.a.3))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.5.a.3) (uncovered_narrow s11.5.a.3))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.5.a.3) (or true (uncovered_broad s11.5.a.3)))))
(assert (let ((a!1 (= (covered s11.5.a.3)
              (and false (not (uncovered_narrow s11.5.a.3))))))
  (=> |rule!s11:s11.5.a| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.5.b.1) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.5.b.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.5.b.1) (uncovered_narrow s11.5.b.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.5.b.1) (or true (uncovered_broad s11.5.b.1)))))
(assert (let ((a!1 (= (covered s11.5.b.1)
              (and false (not (uncovered_narrow s11.5.b.1))))))
  (=> |rule!s11:s11.5.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.5.b.2) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.5.b.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.5.b.2) (uncovered_narrow s11.5.b.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.5.b.2) (or true (uncovered_broad s11.5.b.2)))))
(assert (let ((a!1 (= (covered s11.5.b.2)
              (and false (not (uncovered_narrow s11.5.b.2))))))
  (=> |rule!s11:s11.5.b| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.5.c.1) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.5.c.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.5.c.1) (uncovered_narrow s11.5.c.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.5.c.1) (or true (uncovered_broad s11.5.c.1)))))
(assert (let ((a!1 (= (covered s11.5.c.1)
              (and false (not (uncovered_narrow s11.5.c.1))))))
  (=> |rule!s11:s11.5.c| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.5.c.2) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.5.c.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.5.c.2) (uncovered_narrow s11.5.c.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.5.c.2) (or true (uncovered_broad s11.5.c.2)))))
(assert (let ((a!1 (= (covered s11.5.c.2)
              (and false (not (uncovered_narrow s11.5.c.2))))))
  (=> |rule!s11:s11.5.c| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.5.d.1) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.5.d.1))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.5.d.1) (uncovered_narrow s11.5.d.1))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.5.d.1) (or true (uncovered_broad s11.5.d.1)))))
(assert (let ((a!1 (= (covered s11.5.d.1)
              (and false (not (uncovered_narrow s11.5.d.1))))))
  (=> |rule!s11:s11.5.d| a!1)))
(assert (=> |rule!C3:reader-B-witness| (= (uncovered_broad s11.5.d.2) true)))
(assert (=> |rule!C3:reader-A-witness| (=> true (uncovered_narrow s11.5.d.2))))
(assert (=> |rule!C3:narrow-includes-broad|
    (=> (uncovered_broad s11.5.d.2) (uncovered_narrow s11.5.d.2))))
(assert (=> |rule!C3:closure|
    (=> (uncovered_narrow s11.5.d.2) (or true (uncovered_broad s11.5.d.2)))))
(assert (let ((a!1 (= (covered s11.5.d.2)
              (and false (not (uncovered_narrow s11.5.d.2))))))
  (=> |rule!s11:s11.5.d| a!1)))
(assert (not (covered f)))

(check-sat-assuming (|rule!C3:reader-B-witness| |rule!C3:reader-A-witness| |rule!C3:narrow-includes-broad| |rule!C3:closure| |rule!s11:s11.2.a| |rule!s11:s11.2.b| |rule!s11:s11.2.c| |rule!s11:s11.2.d| |rule!s11:s11.2.e| |rule!s11:s11.2.f| |rule!s11:s11.2.g| |rule!s11:s11.2.h| |rule!s11:s11.2.i| |rule!s11:s11.2.j| |rule!s11:s11.2.k| |rule!s11:s11.2.l| |rule!s11:s11.2.m| |rule!s11:s11.2.n| |rule!s11:s11.2.o| |rule!s11:s11.2.p| |rule!s11:s11.2.q| |rule!s11:s11.2.r| |rule!s11:s11.2.s| |rule!s11:s11.2.t| |rule!s11:s11.2.u| |rule!s11:s11.2.v| |rule!s11:s11.4.a| |rule!s11:s11.4.b| |rule!s11:s11.4.c| |rule!s11:s11.4.d| |rule!s11:s11.4.e| |rule!s11:s11.4.f| |rule!s11:s11.4.g| |rule!s11:s11.4.h| |rule!s11:s11.4.i| |rule!s11:s11.4.j| |rule!s11:s11.4.k| |rule!s11:s11.4.l| |rule!s11:s11.5.a| |rule!s11:s11.5.b| |rule!s11:s11.5.c| |rule!s11:s11.5.d|))
(get-model)
