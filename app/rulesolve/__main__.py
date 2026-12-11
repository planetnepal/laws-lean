"""Run the Art. 57 / Schedule 5 fixture and publish its static report."""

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
    sys.exit(main())
