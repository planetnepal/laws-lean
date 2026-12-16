"""Answer every expected F2 entry of both years: results/answers.jsonl (FY 2083/84),
results/answers-fy2082-83.jsonl (FY 2082/83 rerun) and results/mismatches.md.

Usage: python src/run_cases.py      (from the arm folder or a fault copy; logs to runs/cases.log)
"""
from __future__ import annotations

import json
import sys
import time

from common import PACKET, PACKET_AMEND, RESULTS, Log, load_jsonl
import f2_cases


RUNS_BY_YEAR = [  # (fiscal year, case file, answers file)
    ("fy2083-84", PACKET_AMEND / "cases/f2.fy2083-84.jsonl", "answers.jsonl"),
    ("fy2082-83", PACKET / "cases/f2.fy2082-83.jsonl", "answers-fy2082-83.jsonl"),
]


def main():
    log = Log("cases")
    RESULTS.mkdir(parents=True, exist_ok=True)
    t_all = time.perf_counter()
    report = ["# Mismatches against expected cases (Z3 arm, amended for FY 2083/84)\n"]
    total_mis = 0
    for fy, case_file, out_name in RUNS_BY_YEAR:
        answers, mismatches = [], []

        def record(case, entry, outcome, note):
            a = {"id": case["id"], "readings": entry["readings"], "outcome": outcome, "note": note}
            answers.append(a)
            if outcome != entry["outcome"]:
                mismatches.append((case, entry, outcome, note))

        # --- F2 --------------------------------------------------------------------------------
        log(f"F2 {fy}: start")
        for case in load_jsonl(case_file):
            assert "fy" + case["fiscal_year"] == fy, case["id"]
            for e in case["expected"]:
                o = f2_cases.outcome(case["input"], e["readings"], fy=fy)
                record(case, e, o, f"{fy} tables; Optimize min/max of the tax over the gap variables; equal -> tax")
        log(f"F2 {fy}: done")
        with open(RESULTS / out_name, "w", encoding="utf-8") as f:
            for a in answers:
                f.write(json.dumps(a, ensure_ascii=False) + "\n")
        n_uns = sum(1 for a in answers if "unsettled" in a["outcome"])
        n_unsup = sum(1 for a in answers if "unsupported" in a["outcome"])
        report.append(f"## {fy} ({out_name})\n\nAnswers: {len(answers)}; matching: {len(answers) - len(mismatches)}; "
                      f"not matching: {len(mismatches)}; unsettled answers: {n_uns}; unsupported: {n_unsup}.\n")
        if not mismatches:
            report.append("No mismatches.\n")
        for case, e, o, note in mismatches:
            report.append(f"### {case['id']} {json.dumps(e['readings'])}\n\n- expected: `{json.dumps(e['outcome'], ensure_ascii=False)}`\n"
                          f"- ours: `{json.dumps(o, ensure_ascii=False)}`\n- note: {note}\n- diagnosis: TODO\n")
        log(f"{fy}: answers={len(answers)} mismatches={len(mismatches)} unsettled={n_uns} unsupported={n_unsup}")
        total_mis += len(mismatches)
    (RESULTS / "mismatches.md").write_text("\n".join(report), encoding="utf-8")
    log(f"time={time.perf_counter() - t_all:.1f}s")
    log("DONE")
    return total_mis


if __name__ == "__main__":
    sys.exit(0 if main() == 0 else 1)
