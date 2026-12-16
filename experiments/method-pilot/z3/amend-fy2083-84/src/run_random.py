"""results/random.tsv: FY 2083/84 tax for each random income x each F2 status in the FY 2083/84 case file.

Readings: the adopted ones, and for the pending F2-first-band-scope its first alternative
(all-income). Inputs per status as the cases set them. Where the text leaves a gap (couple with one
exempt spouse) the tax column is `unsettled[min,max]`.
Usage: python src/run_random.py   (logs to runs/random.log)
"""
from __future__ import annotations

import time

import z3

from common import PACKET, PACKET_AMEND, RESULTS, Log, TrackedSolver, frac_out, z3_to_fraction, load_jsonl
import f2_model as M

READINGS = dict(M.DEFAULT_READINGS)   # first alternative of each dispute
FY = M.FY_NEW


def main():
    log = Log("random")
    incomes = [int(l) for l in open(PACKET / "cases/f2.random-incomes.txt") if l.strip()]
    statuses = []
    for c in load_jsonl(PACKET_AMEND / "cases/f2.fy2083-84.jsonl"):
        if c["input"]["status"] not in statuses:
            statuses.append(c["input"]["status"])
    log(f"{FY}: {len(incomes)} incomes x {len(statuses)} statuses, readings {READINGS}")
    rows = []
    for st in statuses:
        t0 = time.perf_counter()
        spec = M.STATUS[st]
        gap = spec["exempt"] == "one spouse"
        ts = TrackedSolver("opt" if gap else "solver")
        tp = M.Taxpayer("r")
        M.encode(ts, tp, spec["schedule"], spec["exempt"], READINGS, fy=FY)
        ts.fact(M.split_facts(tp, spec["split"]))
        ts.fact(tp.female == z3.BoolVal(spec["female"]))
        ts.fact(tp.resident == True)  # noqa: E712
        last = time.perf_counter()
        for i, y in enumerate(incomes):
            vals = []
            for sense in (("min", "max") if gap else ("one",)):
                ts.s.push()
                ts.s.add(tp.y == y)
                if sense == "min":
                    ts.s.minimize(tp.final)
                elif sense == "max":
                    ts.s.maximize(tp.final)
                r, _ = ts.check()
                if r != z3.sat:
                    raise RuntimeError(f"{st} {y}: {r}")
                vals.append(z3_to_fraction(ts.s.model().eval(tp.final, model_completion=True)))
                ts.s.pop()
            if len(vals) == 1 or vals[0] == vals[1]:
                tax = str(frac_out(vals[0]))
            else:
                tax = f"unsettled[{frac_out(vals[0])},{frac_out(vals[1])}]"
            rows.append(f"{y}\t{st}\t{tax}")
            if time.perf_counter() - last > 20:
                last = time.perf_counter()
                log(f"  {st}: {i + 1}/{len(incomes)}")
        log(f"{st}: done in {time.perf_counter() - t0:.1f}s")
    RESULTS.mkdir(parents=True, exist_ok=True)
    with open(RESULTS / "random.tsv", "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")
    log(f"wrote {len(rows)} rows to {RESULTS / 'random.tsv'}")
    log("DONE")


if __name__ == "__main__":
    main()
