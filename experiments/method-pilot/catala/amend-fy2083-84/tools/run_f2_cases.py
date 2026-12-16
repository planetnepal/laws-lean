"""Answer every F2 case of one fiscal year with the Catala encoding.

Usage: python3 tools/run_f2_cases.py --year 2083-84|2082-83 [--src DIR]
FY 2083/84 writes results/answers.jsonl; FY 2082/83 writes
results/answers-fy2082-83.jsonl and results/not-adopted-fy2082-83.jsonl.
Mismatches go to results/mismatches-fy<year>.json.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catala_run import ARM, CASES, F2_SRC, Log, catala, same_outcome  # noqa: E402
from f2_inputs import (outcome_from_answer, query_from_case,  # noqa: E402
                       reading_completions)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ARM))
    ap.add_argument("--year", choices=sorted(CASES), default="2083-84")
    args = ap.parse_args()
    year = args.year
    src_dir = Path(args.src)
    out_dir = src_dir / "results"
    out_dir.mkdir(exist_ok=True)
    log = Log(f"f2-cases-fy{year}")
    log.line(f"source dir {src_dir}")

    cases = [json.loads(l) for l in open(CASES[year])]
    assert all(c["fiscal_year"] == year for c in cases)
    jobs = []  # (case, kind, entry, completion)
    for c in cases:
        for kind in ("expected", "expected_not_adopted"):
            for e in c.get(kind, []):
                for r in reading_completions(e["readings"]):
                    jobs.append((c, kind, e, r))
    queries = [query_from_case(c["input"], c["input"]["status"], r, year)
               for (c, _, _, r) in jobs]
    log.line(f"{len(cases)} cases, {len(jobs)} runs")
    res = catala(F2_SRC, "Batch", {"queries": queries}, log=log, cwd=src_dir)
    if "_error" in res:
        log.line("Batch failed as a whole; falling back to one run per query")
        answers = []
        for q in queries:
            r1 = catala(F2_SRC, "IncomeTax", q, cwd=src_dir)
            answers.append(r1["_error"] if "_error" in r1 else r1["answer"])
    else:
        answers = res["answers"]

    # group the completions of each entry back together
    grouped = {}
    for (c, kind, e, r), a in zip(jobs, answers):
        key = (c["id"], kind, json.dumps(e["readings"], sort_keys=True))
        grouped.setdefault(key, {"case": c, "entry": e, "kind": kind, "runs": []})
        grouped[key]["runs"].append((r, a))

    out = {"expected": [], "expected_not_adopted": []}
    mismatches = []
    for key, g in grouped.items():
        c, e, kind = g["case"], g["entry"], g["kind"]
        outs = []
        for r, a in g["runs"]:
            if isinstance(a, str):
                first = a.splitlines()[0:6]
                outs.append((r, {"unsupported": "catala error: " + " ".join(
                    s.strip("│ ") for s in first)}))
            else:
                outs.append((r, outcome_from_answer(a)))
        first_r, first_o = outs[0]
        agree = all(same_outcome(o, first_o) for _, o in outs)
        if len(outs) > 1:
            note = ("unspecified pending readings run under every alternative ("
                    + "; ".join(json.dumps(r, sort_keys=True) for r, _ in outs)
                    + "): " + ("all agree" if agree else "they DISAGREE; first alternative reported"))
        else:
            note = "run under readings " + json.dumps(first_r, sort_keys=True)
        inp = c["input"]
        if inp["status"].startswith("woman-"):
            elig = inp["status"] == "woman-remuneration" and inp["schedule"] == "individual"
            note += f"; women's rebate eligibility computed by the encoding matches the case flag ({inp['womens_rebate']})" \
                if elig == inp["womens_rebate"] else "; women's rebate flag DIFFERS from computed eligibility"
        rec = {"id": c["id"], "readings": e["readings"], "outcome": first_o, "note": note}
        out[kind].append(rec)
        ok = same_outcome(first_o, e["outcome"]) and agree
        if not ok:
            mismatches.append({"id": c["id"], "kind": kind, "readings": e["readings"],
                               "ours": first_o, "expected": e["outcome"], "note": note})

    main_out = "answers.jsonl" if year == "2083-84" else f"answers-fy{year}.jsonl"
    with open(out_dir / main_out, "w") as f:
        for rec in out["expected"]:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    if out["expected_not_adopted"]:
        with open(out_dir / f"not-adopted-fy{year}.jsonl", "w") as f:
            for rec in out["expected_not_adopted"]:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    (out_dir / f"mismatches-fy{year}.json").write_text(json.dumps(mismatches, indent=1))
    n_exp = len(out["expected"])
    n_mis = sum(1 for m in mismatches if m["kind"] == "expected")
    n_na = len(out["expected_not_adopted"])
    n_na_mis = sum(1 for m in mismatches if m["kind"] != "expected")
    log.line(f"expected entries {n_exp}, mismatches {n_mis}; "
             f"not-adopted entries {n_na}, mismatches {n_na_mis}")
    log.line("DONE")


if __name__ == "__main__":
    main()
