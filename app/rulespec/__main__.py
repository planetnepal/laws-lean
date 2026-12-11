"""Command line: `python -m app.rulespec <command> PATH...`

  validate PATH...   parse and validate .rule files or directories; exit 1 on any error
  conflicts PATH...  validate, then list norm conflicts found by the reference evaluator
  dyadic SRC OUTDIR  write the dyadic encoding derived from each deontic file under SRC
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .encoding import to_dyadic
from .evaluate import evaluate
from .parser import dump
from .validate import has_errors, load_corpus


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.rulespec")
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("validate", "conflicts"):
        p = sub.add_parser(name)
        p.add_argument("paths", nargs="+")
    p = sub.add_parser("dyadic")
    p.add_argument("src")
    p.add_argument("outdir")
    args = ap.parse_args(argv)

    paths = [args.src] if args.command == "dyadic" else args.paths
    files, issues = load_corpus(paths)
    for issue in issues:
        print(issue)
    if has_errors(issues):
        print(f"{len(files)} file(s), {len(issues)} issue(s): invalid", file=sys.stderr)
        return 1

    if args.command == "validate":
        print(f"{len(files)} file(s) valid")
    elif args.command == "conflicts":
        result = evaluate(files)
        for conflict in result.conflicts:
            print(conflict)
        print(f"{len(result.conflicts)} conflict(s), {len(result.unresolved)} unresolved")
        return 2 if result.unresolved else 0
    else:
        out = Path(args.outdir)
        out.mkdir(parents=True, exist_ok=True)
        for rf in files:
            if rf.encoding == "deontic":
                target = out / (rf.path.stem + ".dyadic.rule")
                target.write_text(dump(to_dyadic(rf)), encoding="utf-8")
                print(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
