"""Run the Art. 57 / Schedule 5 fixture and publish its static report.

`python -m app.rulesolve lean ...` runs the Lean 4 backend instead (see app/rulesolve/lean_cli.py), and
`python -m app.rulesolve z3 ...` the Z3 checker for the fiscal slices (app/rulesolve/z3_check.py), and
`python -m app.rulesolve clingo ...` the clingo checker for slice C (app/rulesolve/clingo_c.py), and
`python -m app.rulesolve faults ...` the seeded-fault suite (app/rulesolve/faults.py), and
`python -m app.rulesolve gold ...` the gold set and precision (app/rulesolve/gold.py), and
`python -m app.rulesolve catala ...` the Catala twin checked against Lean (app/rulesolve/catala_check.py)."""

import argparse
from pathlib import Path
import sys

from app.report.pilot import render
from app.rulesolve import check
from app.rulespec.validate import has_errors, load_corpus

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests/seeded-faults/np-art57-sch5"
REPORT = ROOT / "reports/published/pilot.html"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=REPORT)
    args = parser.parse_args()
    files, issues = load_corpus(FIXTURE)
    for issue in issues:
        print(issue, file=sys.stderr)
    if not files or has_errors(issues):
        print("missing or invalid pilot fixture", file=sys.stderr)
        return 1
    try:
        result = check(files)
        args.output.write_text(render(files, result), encoding="utf-8")
    except (ValueError, RuntimeError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"{result.status.upper()} · {len(result.core)} assertions in core · {args.output}")
    return 2 if result.status == "unsat" else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["lean"]:
        from app.rulesolve.lean_cli import run
        sys.exit(run(sys.argv[2:]))
    if sys.argv[1:2] == ["gold"]:
        from app.rulesolve.gold import run
        sys.exit(run(sys.argv[2:]))
    if sys.argv[1:2] == ["faults"]:
        from app.rulesolve.faults import run
        sys.exit(run(sys.argv[2:]))
    if sys.argv[1:2] == ["clingo"]:
        from app.rulesolve.clingo_c import run
        sys.exit(run(sys.argv[2:]))
    if sys.argv[1:2] == ["catala"]:
        from app.rulesolve.catala_check import run
        sys.exit(run(sys.argv[2:]))
    if sys.argv[1:2] == ["z3"]:
        from app.rulesolve.z3_check import run
        sys.exit(run(sys.argv[2:]))
    sys.exit(main())
