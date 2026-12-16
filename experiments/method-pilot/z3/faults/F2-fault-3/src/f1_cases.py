"""Answer F1 cases: solve, then prove the answer unique by blocking it (unsat)."""
from __future__ import annotations

import z3

from common import TrackedSolver
import f1_model as M


def solve(inp: dict, readings: dict, table=None):
    ts = TrackedSolver()
    pool = z3.Int("pool")
    ts.fact(pool == inp["pool"])
    if "affected_provinces" in inp:
        out = M.royalty(ts, pool, inp["affected_provinces"], inp["affected_locals"],
                        inp.get("dcc_weight", 0), readings, table=table)
    else:
        out = M.split(ts, inp["provision"], pool, readings, table=table)
    r, _ = ts.check()
    if r == z3.unsat:
        return {"unsat": ts.minimal_core()}
    if r != z3.sat:
        return {"unknown": str(r)}
    m = ts.s.model()
    vals = {k: m.eval(v, model_completion=True).as_long() for k, v in out.items()}
    # uniqueness: no other assignment of the shares satisfies the rules
    ts.fact(z3.Or([v != vals[k] for k, v in out.items()]))
    r2, _ = ts.check()
    return {"shares": vals, "unique": r2 == z3.unsat}


def outcome(inp: dict, readings: dict, table=None):
    """Outcome under `readings`; for {} every test convention of F1-round must agree."""
    if "F1-round" in readings:
        conventions = [readings["F1-round"]]
    else:
        conventions = M.ROUNDINGS
    results = []
    for conv in conventions:
        res = solve(inp, {**readings, "F1-round": conv}, table)
        results.append((conv, res))
    first = results[0][1]
    if "unsat" in first:
        core = first["unsat"]
        if all("unsat" in r for _, r in results):
            note = f"no allocation satisfies the rules (core {core})"
            if "sch4.explanation1:conserve" in core:
                return ({"unsettled": "The Act does not say who takes the 25% local column when no "
                         "local level is affected."} if not inp.get("affected_locals") else
                        {"unsettled": "The Act does not say who takes the 25% province column when "
                         "no province is affected."}), note
            return {"unsupported": note}, note
    if any("shares" not in r for _, r in results):
        return {"unsupported": str(results)}, str(results)
    shares = [r["shares"] for _, r in results]
    uniq = all(r["unique"] for _, r in results)
    if all(s == shares[0] for s in shares):
        return {"shares": shares[0]}, f"conventions {conventions} agree; unique={uniq}"
    return ({"unsettled": {c: r["shares"] for c, r in results}},
            f"conventions disagree: {[(c, r['shares']) for c, r in results]}")
