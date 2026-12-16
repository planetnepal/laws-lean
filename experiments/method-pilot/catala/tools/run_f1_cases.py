"""Answer every F1 case with the Catala encoding.

Usage: python3 tools/run_f1_cases.py [--src DIR]
Writes results/f1-answers.jsonl and results/f1-mismatches.json under DIR.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catala_run import ARM, PACKET, F1_SRC, Log, catala, same_outcome  # noqa: E402
from f1_inputs import completions, outcome, queries_for_case  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ARM))
    args = ap.parse_args()
    src_dir = Path(args.src)
    out_dir = src_dir / "results"
    out_dir.mkdir(exist_ok=True)
    log = Log("f1-cases")
    log.line(f"source dir {src_dir}")

    cases = [json.loads(l) for l in open(PACKET / "cases" / "f1.jsonl")]
    jobs = []
    for c in cases:
        for e in c["expected"]:
            for r in completions(e["readings"]):
                qs, names = queries_for_case(c["input"], r)
                for q in qs:
                    jobs.append((c, e, r, q, names))
    log.line(f"{len(cases)} cases, {len(jobs)} runs")
    res = catala(F1_SRC, "Batch", {"queries": [j[3] for j in jobs]}, log=log,
                 cwd=src_dir)
    if "_error" in res:
        log.line("Batch failed as a whole; one run per query")
        results = []
        for j in jobs:
            r1 = catala(F1_SRC, "RevenueSharing", j[3], cwd=src_dir)
            results.append({"_error": r1["_error"]} if "_error" in r1 else
                           {"answer": r1["answer"],
                            "admissible_under_act_silent": r1["admissible_under_act_silent"],
                            "ratios_sum_to_one": r1["ratios_sum_to_one"]})
    else:
        results = res["results"]

    grouped = {}
    for (c, e, r, q, names), res1 in zip(jobs, results):
        key = (c["id"], json.dumps(e["readings"], sort_keys=True))
        g = grouped.setdefault(key, {"case": c, "entry": e, "runs": []})
        if "_error" in res1:
            o = {"unsupported": "catala error: " + " ".join(
                s.strip("│ ") for s in res1["_error"].splitlines()[:6])}
            adm = None
        else:
            o = outcome(res1["answer"], names, c["input"]["provision"])
            adm = res1["admissible_under_act_silent"]
        g["runs"].append((r, q["revenue"], o, adm))

    answers, mismatches = [], []
    for g in grouped.values():
        c, e = g["case"], g["entry"]
        first_r, _, first_o, _ = g["runs"][0]
        agree = all(same_outcome(o, first_o) for _, _, o, _ in g["runs"])
        rs = sorted({json.dumps(r, sort_keys=True) for r, _, _, _ in g["runs"]})
        heads = sorted({json.dumps(h) for _, h, _, _ in g["runs"]})
        note = (f"run under readings {'; '.join(rs)} and revenue heads "
                f"{', '.join(heads)}: " + ("all agree" if agree else
                                            "they DISAGREE; first reported"))
        adms = {a for _, _, _, a in g["runs"] if a is not None}
        if "shares" in first_o:
            note += ("; within the admissible class of reading D-act-silent"
                     if adms == {True} else
                     "; OUTSIDE the admissible class of reading D-act-silent"
                     if adms == {False} else "; D-admissibility differs between runs")
        answers.append({"id": c["id"], "readings": e["readings"], "outcome": first_o,
                        "note": note})
        if not (agree and same_outcome(first_o, e["outcome"])):
            mismatches.append({"id": c["id"], "readings": e["readings"],
                               "ours": first_o, "expected": e["outcome"], "note": note})

    with open(out_dir / "f1-answers.jsonl", "w") as f:
        for a in answers:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    (out_dir / "f1-mismatches.json").write_text(json.dumps(mismatches, indent=1))
    log.line(f"expected entries {len(answers)}, mismatches {len(mismatches)}")
    log.line("DONE")


if __name__ == "__main__":
    main()
