"""Answer every expected entry of every case; write results/answers.jsonl and results/mismatches.md.

Usage: python src/run_cases.py      (from the arm folder or a fault copy; logs to runs/cases.log)
"""
from __future__ import annotations

import json
import sys
import time

from common import PACKET, RESULTS, Log, load_jsonl
import c_model
import c_queries
import f1_cases
import f2_cases


def main():
    log = Log("cases")
    RESULTS.mkdir(parents=True, exist_ok=True)
    answers, mismatches = [], []
    t_all = time.perf_counter()

    def record(case, entry, outcome, note):
        a = {"id": case["id"], "readings": entry["readings"], "outcome": outcome, "note": note}
        answers.append(a)
        if outcome != entry["outcome"]:
            mismatches.append((case, entry, outcome, note))

    # --- C: (level, matter) -----------------------------------------------------------------
    log("C matters: start")
    cm = c_model.CModel()
    m = cm.model()
    for case in load_jsonl(PACKET / "cases/c-matters.jsonl"):
        for e in case["expected"]:
            o = c_queries.matter_outcome(cm, m, case["input"]["matter"], case["input"]["level"])
            record(case, e, o, "grants/prevails/overlaps evaluated in the Z3 model of arts 57-58, sch5-9 and matters.json")
    log("C matters: done")
    # --- C: LGOA functions --------------------------------------------------------------------
    log("C functions: start")
    cov = {rd: c_queries.Coverage(cm, rd) for rd in ("narrow", "broad")}
    for case in load_jsonl(PACKET / "cases/c-functions.jsonl"):
        f = case["input"]["function"]
        for e in case["expected"]:
            rd = e["readings"].get("C3-breadth")
            outs = {x: cov[x].is_covered(f) for x in ([rd] if rd else ["narrow", "broad"])}
            if len(set(outs.values())) == 1:
                o = {"covered": next(iter(outs.values()))}
            else:
                o = {"unsettled": f"depends on C3-breadth: {outs}"}
            note = f"C3-breadth readings evaluated: {outs}"
            if "also_listed_as" in case:
                note += (f"; also listed as {case['also_listed_as']}: kind is exclusive under "
                         "C2-dup=local-scale-exclusive, concurrent otherwise")
            record(case, e, o, note)
    log("C functions: done")
    # --- C: synthetic laws --------------------------------------------------------------------
    log("C laws: start")
    for case in load_jsonl(PACKET / "cases/c-laws.jsonl"):
        for e in case["expected"]:
            cmr = c_model.CModel(e["readings"])
            o, x = c_queries.law_outcome(cmr, case["input"])
            record(case, e, o, f"input as translated: {json.dumps(x)}")
    log("C laws: done")
    # --- F1 ------------------------------------------------------------------------------------
    log("F1: start")
    for case in load_jsonl(PACKET / "cases/f1.jsonl"):
        for e in case["expected"]:
            o, note = f1_cases.outcome(case["input"], e["readings"])
            record(case, e, o, note)
    log("F1: done")
    # --- F2 ------------------------------------------------------------------------------------
    log("F2: start")
    for case in load_jsonl(PACKET / "cases/f2.fy2082-83.jsonl"):
        for e in case["expected"]:
            o = f2_cases.outcome(case["input"], e["readings"])
            record(case, e, o, "Optimize min/max of the tax over the gap variables; equal -> tax")
    log("F2: done")

    with open(RESULTS / "answers.jsonl", "w", encoding="utf-8") as f:
        for a in answers:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    n_uns = sum(1 for a in answers if "unsettled" in a["outcome"])
    n_unsup = sum(1 for a in answers if "unsupported" in a["outcome"])
    with open(RESULTS / "mismatches.md", "w", encoding="utf-8") as f:
        f.write("# Mismatches against expected cases (Z3 arm)\n\n")
        f.write(f"Answers: {len(answers)}; matching: {len(answers) - len(mismatches)}; "
                f"not matching: {len(mismatches)}; unsettled answers: {n_uns}; unsupported: {n_unsup}.\n\n")
        if not mismatches:
            f.write("No mismatches.\n")
        for case, e, o, note in mismatches:
            f.write(f"## {case['id']} {json.dumps(e['readings'])}\n\n- expected: `{json.dumps(e['outcome'], ensure_ascii=False)}`\n"
                    f"- ours: `{json.dumps(o, ensure_ascii=False)}`\n- note: {note}\n- diagnosis: TODO\n\n")
    log(f"answers={len(answers)} mismatches={len(mismatches)} unsettled={n_uns} unsupported={n_unsup} "
        f"time={time.perf_counter() - t_all:.1f}s")
    log("DONE")
    return len(mismatches)


if __name__ == "__main__":
    sys.exit(0 if main() == 0 else 1)
