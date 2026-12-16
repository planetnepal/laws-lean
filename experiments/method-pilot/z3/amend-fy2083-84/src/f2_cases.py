"""Answer F2 cases with the Z3 encoding: Optimize min and max of the tax over the gap variables."""
from __future__ import annotations

import z3

from common import TrackedSolver, z3_to_fraction, frac_out
import f2_model as M


def tax_range(inp: dict, readings: dict, status: str | None = None, sched_data=None, fy: str = M.FY):
    """Return (min, max) of the final tax as Fractions, for one concrete input."""
    st = M.STATUS[status or inp["status"]]
    res = []
    for sense in ("min", "max"):
        ts = TrackedSolver("opt")
        tp = M.Taxpayer("c")
        M.encode(ts, tp, inp.get("schedule", st["schedule"]), inp.get("first_band_exempt", st["exempt"]),
                 readings, sched_data=sched_data, fy=fy)
        ts.fact(tp.y == inp["taxable_income"])
        ts.fact(tp.emp == inp["employment_income"])
        ts.fact(tp.oth == inp["other_income"])
        ts.fact(tp.female == z3.BoolVal(st["female"]))
        ts.fact(tp.resident == True)  # noqa: E712  every case is a resident natural person
        h = ts.s.minimize(tp.final) if sense == "min" else ts.s.maximize(tp.final)
        r, _ = ts.check()
        if r != z3.sat:
            raise RuntimeError(f"{r} for {inp} {readings}")
        res.append(z3_to_fraction(ts.s.model().eval(tp.final, model_completion=True)))
    return res[0], res[1]


def outcome(inp: dict, readings: dict, sched_data=None, fy: str = M.FY):
    lo, hi = tax_range(inp, readings, sched_data=sched_data, fy=fy)
    if lo == hi:
        return {"tax": frac_out(lo)}
    return {"unsettled": {"min": frac_out(lo), "max": frac_out(hi)}}
