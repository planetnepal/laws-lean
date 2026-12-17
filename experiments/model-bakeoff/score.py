"""Score a bake-off run: precision and recall over facts (F, L), label accuracy (O), speed.

Usage: .venv/bin/python experiments/model-bakeoff/score.py RUN_DIR [--md OUT.md] [--json OUT.json]
Writes no clause text: only ids, counts and the facts that differ.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from bakeoff import parse_facts, parse_label  # noqa: E402


def score(path: Path) -> dict:
    recs = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l]
    s = {"model": path.stem, "n": len(recs), "errors": sum(1 for r in recs if r["error"]),
         "secs": round(sum(r["secs"] for r in recs), 1), "tasks": {}, "misses": []}
    for t in ("F", "L"):
        tp = fp = fn = exact = 0
        rs = [r for r in recs if r["task"] == t]
        for r in rs:
            got, gold = set(parse_facts(r["response"])), set(r["gold"])
            tp += len(got & gold)
            fp += len(got - gold)
            fn += len(gold - got)
            exact += got == gold
            if got != gold:
                s["misses"].append({"id": r["id"], "extra": sorted(got - gold), "missing": sorted(gold - got)})
        p = tp / (tp + fp) if tp + fp else 0.0
        rc = tp / (tp + fn) if tp + fn else 0.0
        s["tasks"][t] = {"files": len(rs), "exact_files": exact, "tp": tp, "fp": fp, "fn": fn,
                         "precision": round(p, 3), "recall": round(rc, 3)}
    rs = [r for r in recs if r["task"] == "O"]
    right = 0
    for r in rs:
        got = parse_label(r["response"])
        right += got == r["gold"][0]
        if got != r["gold"][0]:
            s["misses"].append({"id": r["id"], "got": got, "signed": r["gold"][0]})
    s["tasks"]["O"] = {"pairs": len(rs), "right": right}
    return s


def table(scores: list[dict]) -> str:
    lines = ["| Model | F facts: precision / recall (files exact) | L items: precision / recall (headings exact) | O labels right | Errors | Total time |",
             "|---|---|---|---|---|---|"]
    for s in scores:
        f, l, o = s["tasks"]["F"], s["tasks"]["L"], s["tasks"]["O"]
        lines.append(f"| {s['model']} | {f['precision']:.0%} / {f['recall']:.0%} ({f['exact_files']}/{f['files']}) | "
                     f"{l['precision']:.0%} / {l['recall']:.0%} ({l['exact_files']}/{l['files']}) | "
                     f"{o['right']}/{o['pairs']} | {s['errors']} | {s['secs']:.0f}s |")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args()
    scores = [score(p) for p in sorted(Path(a.run).glob("*.jsonl"))]
    md = table(scores)
    print(md)
    if a.md:
        Path(a.md).write_text(md + "\n", encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(scores, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
