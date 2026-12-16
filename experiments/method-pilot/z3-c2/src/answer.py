"""Answer every slice C case (c-matters, c-functions, c-laws) under each expected entry's readings.

Usage: python src/answer.py [OUTDIR]   (default: results/)
Writes OUTDIR/answers.jsonl, OUTDIR/answers_not_adopted.jsonl, OUTDIR/compare.json
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data  # noqa: E402
from cmodel import CModel, OUTCOME_TEXT  # noqa: E402
from queries import (matter_case, function_case, law_outcome, all_values, dup_kind,  # noqa: E402
                     OTHER_LAW, LGOA_BASIS)

CASES = os.path.join(data.PACKET, "cases")


def log(msg):
    print(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), msg, flush=True)


def readings_for(entry, case):
    rd = dict(entry.get("readings", {}))
    for a in case.get("assumes", []):
        k, v = a.split("=", 1)
        rd.setdefault(k, v)
    return rd


def law_answer(M, s, case):
    inp = case["input"]
    other = OTHER_LAW[inp["other_law"]]
    basis = LGOA_BASIS.get(inp["law"])
    missing = [i for i in list(inp["matters"]) + (other[2] if other else []) if i not in M.I]
    if missing:
        return {"unsupported": f"{missing} not items of Schedules 5-9 in this encoding"}, 0.0
    term = law_outcome(M, case["id"], inp["enacted_by"], list(inp["matters"]), other, basis)
    vals, secs = all_values(s, term)
    names = sorted(OUTCOME_TEXT[str(v)] for v in vals)
    if len(names) == 1:
        return {"law": names[0]}, secs
    return {"unsettled": "outcome depends on a reading left open: " + " | ".join(names)}, secs


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    M = CModel()
    log(f"model built: {len(M.facts)} facts, {len(M.item_ids)} items, {len(M.fns)} functions "
        f"({time.time()-t0:.2f}s)")
    solvers = {}

    def solver_for(rd):
        key = json.dumps(rd, sort_keys=True)
        if key not in solvers:
            s = M.solver(rd)
            r = s.check()
            assert str(r) == "sat", f"premises unsatisfiable under {rd}: {r}"
            solvers[key] = s
        return solvers[key]

    out, extra, cmp_rows = [], [], []
    for fname, kind in (("c-matters.jsonl", "matter"), ("c-functions.jsonl", "function"),
                        ("c-laws.jsonl", "law")):
        rows = [json.loads(l) for l in open(os.path.join(CASES, fname))]
        tf = time.time()
        for case in rows:
            for which, entries in (("expected", case["expected"]),
                                   ("expected_not_adopted", case.get("expected_not_adopted", []))):
                for entry in entries:
                    rd = readings_for(entry, case)
                    s = solver_for(rd)
                    t1 = time.time()
                    note = ""
                    if kind == "matter":
                        o = matter_case(M, s, case["input"]["matter"], case["input"]["level"])
                    elif kind == "function":
                        o = function_case(M, s, case["input"]["function"])
                        dk = dup_kind(M, s, case["input"]["function"])
                        if dk:
                            note = f"also listed (C2-dup): kind under these readings = {dk['kind']} via {dk['items']}"
                    else:
                        o, _ = law_answer(M, s, case)
                    secs = time.time() - t1
                    rec = {"id": case["id"], "readings": entry.get("readings", {}), "outcome": o,
                           "note": (note + f" [solve {secs*1000:.0f} ms]").strip()}
                    (out if which == "expected" else extra).append(rec)
                    cmp_rows.append({"id": case["id"], "which": which, "readings": entry.get("readings", {}),
                                     "expected": entry["outcome"], "got": o, "match": o == entry["outcome"]})
        log(f"{fname}: {len(rows)} cases in {time.time()-tf:.2f}s")
    with open(os.path.join(outdir, "answers.jsonl"), "w") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(outdir, "answers_not_adopted.jsonl"), "w") as f:
        for r in extra:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(outdir, "compare.json"), "w") as f:
        json.dump(cmp_rows, f, indent=1, ensure_ascii=False)
    exp = [c for c in cmp_rows if c["which"] == "expected"]
    n_unset = sum(1 for c in exp if "unsettled" in c["got"])
    n_unsup = sum(1 for c in exp if "unsupported" in c["got"])
    n_match = sum(1 for c in exp if c["match"])
    log(f"expected entries: {len(exp)}; match {n_match}; mismatch {len(exp)-n_match} "
        f"(of which unsettled {n_unset}, unsupported {n_unsup}); "
        f"not-adopted entries: {len(cmp_rows)-len(exp)}, match "
        f"{sum(1 for c in cmp_rows if c['which'] != 'expected' and c['match'])}; total {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "results"))
