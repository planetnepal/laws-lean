"""Tax for every random income and every F2 status in the cases.

Usage: python3 tools/run_random.py [--src DIR] [--year 2083-84|2082-83]
Readings: the adopted ones, and for each pending dispute its first
alternative (F2-first-band-scope = all-income). FY 2083/84 writes
results/random.tsv; FY 2082/83 writes results/random-fy2082-83.tsv.
An open answer is written as `unsettled:<min>..<max>`.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catala_run import ARM, CASES, PACKET, F2_SRC, Log, catala  # noqa: E402
from f2_inputs import outcome_from_answer, query_for_status  # noqa: E402


def statuses(year):
    seen = []
    for l in open(CASES[year]):
        s = json.loads(l)["input"]["status"]
        if s not in seen:
            seen.append(s)
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ARM))
    ap.add_argument("--year", choices=sorted(CASES), default="2083-84")
    args = ap.parse_args()
    year = args.year
    src_dir = Path(args.src)
    (src_dir / "results").mkdir(exist_ok=True)
    log = Log(f"f2-random-fy{year}")
    incomes = [int(x) for x in open(PACKET / "cases" / "f2.random-incomes.txt").read().split()]
    log.line(f"{len(incomes)} incomes, statuses {statuses(year)}")
    rows = []
    for st in statuses(year):
        qs = [query_for_status(st, y, year=year) for y in incomes]
        res = catala(F2_SRC, "Batch", {"queries": qs}, log=log, cwd=src_dir,
                     timeout=900)
        if "_error" in res:
            log.line(f"FAILED status {st}: {res['_error'][:300]}")
            sys.exit(1)
        for y, a in zip(incomes, res["answers"]):
            o = outcome_from_answer(a)
            if "tax" in o:
                rows.append(f"{y}\t{st}\t{o['tax']}")
            else:
                u = o["unsettled"]
                rows.append(f"{y}\t{st}\tunsettled:{u['min']}..{u['max']}")
        log.line(f"status {st} done")
    name = "random.tsv" if year == "2083-84" else f"random-fy{year}.tsv"
    (src_dir / "results" / name).write_text("\n".join(rows) + "\n")
    log.line(f"wrote {len(rows)} rows")
    log.line("DONE")


if __name__ == "__main__":
    main()
