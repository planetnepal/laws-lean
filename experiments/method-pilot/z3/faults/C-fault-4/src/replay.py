"""Replay a saved witness through the case path (a fresh solver per point), and print the verdict.

Usage: python src/replay.py witnesses/<qid>.json      (run from the arm folder)
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as Fr

import z3

from common import TrackedSolver, z3_to_fraction, frac_out
import f1_cases
import f2_model as M


def f2_tax(status, readings, y, theta=None, g=None):
    spec = M.STATUS[status]
    ts = TrackedSolver()
    tp = M.Taxpayer("x")
    M.encode(ts, tp, spec["schedule"], spec["exempt"], readings)
    ts.fact(M.split_facts(tp, spec["split"]))
    ts.fact(tp.female == z3.BoolVal(spec["female"]))
    ts.fact(tp.resident == True)  # noqa: E712
    ts.fact(tp.y == y)
    if theta is not None:
        ts.fact(tp.theta == z3.RealVal(str(theta)))
    if g is not None:
        ts.fact(tp.g == z3.BoolVal(g == "True"))
    r, _ = ts.check()
    assert r == z3.sat, r
    return z3_to_fraction(ts.s.model().eval(tp.final, model_completion=True))


def main(path):
    w = json.load(open(path))
    k = w["kind"]
    if k == "F2-pair":
        t1 = f2_tax(w["status"], w["readings"], w["y1"], w["gap"]["theta"], w["gap"]["g"])
        t2 = f2_tax(w["status"], w["readings"], w["y2"], w["gap"]["theta"], w["gap"]["g"])
        print(f"status={w['status']} readings={w['readings']} gap={w['gap']}")
        print(f"tax({w['y1']}) = {frac_out(t1)}  tax({w['y2']}) = {frac_out(t2)}  difference = {frac_out(t2 - t1)}")
        if "limit" in w:
            lim = Fr(w["limit"])
            print(f"F2d limit per paisa = {frac_out(lim)}: {'VIOLATED' if t2 - t1 > lim * (w['y2'] - w['y1']) else 'holds'}")
        else:
            print(f"F2c: {'VIOLATED (tax falls)' if w['y1'] < w['y2'] and t1 > t2 else 'holds'}")
    elif k == "F2-point":
        t = f2_tax(w["status"], w["readings"], w["y"])
        print(f"tax({w['y']}) = {frac_out(t)}: F2a {'VIOLATED' if (w['y'] == 0 and t != 0) or t < 0 else 'holds'}")
    elif k == "F2-e":
        a = f2_tax(w["status"], w["readings"], w["y"])
        b = f2_tax(w["exempt_status"], w["readings"], w["y"])
        print(f"tax plain = {frac_out(a)}, tax exempt = {frac_out(b)}, saving = {frac_out(a - b)}")
    elif k == "F1":
        print(f1_cases.solve({"provision": w["provision"], "pool": w["pool"]}, w["readings"]))
    elif k == "F1-mono":
        a = f1_cases.solve({"provision": w["provision"], "pool": w["pool1"]}, w["readings"])
        b = f1_cases.solve({"provision": w["provision"], "pool": w["pool2"]}, w["readings"])
        print(f"pool {w['pool1']}: {a}\npool {w['pool2']}: {b}")
        bad = [x for x in a["shares"] if a["shares"][x] > b["shares"][x]]
        print(f"F1b monotone: {'VIOLATED for ' + str(bad) if bad else 'holds'}")
    else:
        raise ValueError(k)


if __name__ == "__main__":
    main(sys.argv[1])
