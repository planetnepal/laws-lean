"""`python -m app.rulesolve lean`: build the Lean backend, check it, answer cases, write a JSON summary.

    python -m app.rulesolve lean                       # every signed case; summary to stdout
    python -m app.rulesolve lean --summary out.json    # ... and to a file (for the report)
    python -m app.rulesolve lean --cases my.jsonl --answers answers.jsonl

Cases are JSON lines in the signed case format (experiments/method-pilot/cases/README.md): `id` and
`input`, and either `expected` (answers are then compared) or optional `readings`. Answers are JSON
lines: id, readings, outcome, note, and `correct` when there was something to compare with.
Exit code: 0 when everything holds, 1 when a check fails, 2 on bad input.
"""

import argparse
import json
from pathlib import Path
import sys

from app.rulesolve import lean_backend as lean
from app.rulesolve import lean_gen


def run(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.rulesolve lean", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", type=Path, nargs="*", help="JSON-lines case files (default: every signed case)")
    ap.add_argument("--answers", type=Path, help="write the answers here as JSON lines")
    ap.add_argument("--summary", type=Path, help="write the JSON summary here as well as to stdout")
    ap.add_argument("--no-build", action="store_true", help="use the executable as last built")
    a = ap.parse_args(argv)

    stale = [s for s, (gen, path) in lean_gen.TARGETS.items() if path.read_text(encoding="utf-8") != gen()]
    if not a.no_build:
        lean.build()
    ax = lean.axioms()
    deps = lean.dependencies()
    links = lean.links(deps)
    try:
        cases = None if not a.cases else [
            (None, json.loads(line)) for p in a.cases for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
        answers = lean.answer(cases=cases)
    except (ValueError, KeyError) as exc:
        print(f"bad case: {exc}", file=sys.stderr)
        return 2

    if a.answers:
        with a.answers.open("w", encoding="utf-8") as fh:
            for x in answers:
                rec = {"id": x.case["id"], "readings": x.entry["readings"], "outcome": x.outcome, "note": x.note}
                if x.correct is not None:
                    rec["correct"] = x.correct
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    wrong = [{"id": x.case["id"], "readings": x.entry["readings"], "expected": x.entry["outcome"], "got": x.outcome}
             for x in answers if x.correct is False]
    summary = {
        "data_current": not stale, "stale_data": stale,
        "axioms": {"theorems": ax.theorems, "sorry": ax.sorry, "disallowed": {k: sorted(v) for k, v in ax.disallowed.items()}},
        "links": {"unknown": {k: sorted(v) for k, v in links.unknown.items()}, "uncited": sorted(links.uncited)},
        "cases": {"answered": len(answers), "compared": sum(x.correct is not None for x in answers),
                  "correct": sum(x.correct is True for x in answers), "wrong": wrong},
        "properties": [{"theorem": t, "status": s, "axioms": (ax.used or {}).get(t, []), "rests_on": sorted(rs)}
                       for t, (s, rs) in links.status.items()],
    }
    text = json.dumps(summary, indent=1, ensure_ascii=False)
    if a.summary:
        a.summary.write_text(text + "\n", encoding="utf-8")
    print(text)
    ok = not stale and not ax.sorry and not ax.disallowed and not links.unknown and not links.uncited and not wrong
    return 0 if ok else 1
