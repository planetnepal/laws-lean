"""CLI for Phase 2 argument mapping and encoding/reading divergence analysis.

  python -m app.argue [--run ID] [--out FILE]
      Build the argument map and divergence analysis for a run (default latest) and print a summary.

  python -m app.argue --draft-counter FINDING_ID [--reader agy:gemini-4-neon-low]
      Ask an LLM backend to draft an additional `llm-suggested` counter-argument for one finding.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from app.report.findings import rule_files
from app.translate.review import DEFAULT_PRIMARY, make_ask
from .map import build_argument_map, draft_counter_argument

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "runs"


def _latest_run() -> Path | None:
    runs = sorted(p for p in RUNS.glob("*/findings.json"))
    return runs[-1].parent if runs else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.argue")
    ap.add_argument("--run", help="run id under runs/ (default: latest with findings.json)")
    ap.add_argument("--out", type=Path, help="write arguments JSON to this file")
    ap.add_argument("--draft-counter", metavar="FINDING_ID", help="draft an llm-suggested counter-argument for one finding")
    ap.add_argument("--reader", default=DEFAULT_PRIMARY, help=f"reader spec for --draft-counter (default {DEFAULT_PRIMARY})")
    ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args(argv)

    run_dir = RUNS / args.run if args.run else _latest_run()
    if not run_dir or not (run_dir / "findings.json").exists():
        print("no run with findings.json; run `tools/laws run` first", file=sys.stderr)
        return 2

    findings_data = json.loads((run_dir / "findings.json").read_text(encoding="utf-8"))
    files = rule_files()
    arg_map = build_argument_map(findings_data, files)

    if args.draft_counter:
        node = arg_map["by_finding"].get(args.draft_counter)
        if not node:
            print(f"unknown finding id {args.draft_counter!r}", file=sys.stderr)
            return 2
        ask = make_ask(args.reader, timeout=args.timeout)
        edge = draft_counter_argument(node, ask=ask)
        print(json.dumps(edge.to_dict(), indent=2, ensure_ascii=False))
        return 0

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(arg_map, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    s = arg_map["summary"]
    enc = arg_map["divergence"]["encoding"]
    c3 = arg_map["divergence"]["c3_breadth_divergence"]
    print(
        f"arguments: {s['finding_nodes']} finding nodes ({s['findings_with_counter_argument']} with counter-argument), "
        f"{s['rights_nodes']} rights argument-only nodes"
    )
    print(
        f"divergence: encodings paired={enc['paired']} deontic_only={enc['deontic_only']} "
        f"substantive={len(enc['substantive_divergences'])} | "
        f"readings={s['reading_disputes']} | C3 narrow-only={c3['narrow_only_count']} both={c3['both_readings_count']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
