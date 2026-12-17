"""Drafting step CLI.

  python -m app.translate draft --slice f1 --clause s7.2 [--out DIR]
      Draft one clause; write <id>.rule (status llm-suggested) and print accepted and rejected facts.

  python -m app.translate eval [--slice NAME ...] [--limit N] [--out DIR]
      The gold-set measurement: redraft every signed rule's clause (that clause never appears as an
      example) and score the accepted facts against the signed ones, per slice and overall.

Output goes to runs/translate-<UTC time>/ (gitignored: drafts quote clause text): translate.log,
drafts/*.rule, results.jsonl and, for eval, scores.json.
"""

import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from app.translate.draft import ROOT, ModelError, call_model, draft, signed_rules, slices

LOG: Path | None = None


def log(msg: str) -> None:
    line = f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {msg}"
    print(line, flush=True)
    if LOG:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(line + "\n")


def norm(fact: str) -> str:
    return re.sub(r"\s+", "", fact).lower()


def run_one(name: str, cid: str, out: Path) -> dict:
    t0 = time.time()
    try:
        d = draft(name, cid, ask=lambda p: call_model(p, log=log))
    except (ModelError, KeyError, json.JSONDecodeError) as exc:
        log(f"  {name} {cid}: FAILED {exc}")
        return {"slice": name, "clause": cid, "error": str(exc), "secs": round(time.time() - t0, 1)}
    if d.text:
        path = out / "drafts" / f"{name.replace('/', '_')}_{cid}.rule"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(d.text, encoding="utf-8")
    log(f"  {name} {cid}: {len(d.accepted)} accepted, {len(d.rejected)} rejected, {time.time() - t0:.0f}s")
    for r in d.rejected:
        log(f"    rejected {r['fact']}: {r['why']}")
    return {"slice": name, "clause": cid, "model": d.model, "accepted": d.accepted, "rejected": d.rejected,
            "prompt_sha": d.prompt_sha, "secs": round(time.time() - t0, 1)}


def main() -> int:
    global LOG
    ap = argparse.ArgumentParser(prog="python -m app.translate")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("draft")
    a1.add_argument("--slice", required=True)
    a1.add_argument("--clause", required=True)
    a2 = sub.add_parser("eval")
    a2.add_argument("--slice", action="append")
    a2.add_argument("--limit", type=int, default=0)
    for a in (a1, a2):
        a.add_argument("--out", default=str(ROOT / "runs" / ("translate-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    LOG = out / "translate.log"
    log(f"log: {LOG}")
    known = slices()

    if args.cmd == "draft":
        if args.slice not in known:
            log(f"unknown slice {args.slice!r}; known: {', '.join(known)}")
            return 2
        r = run_one(args.slice, args.clause, out)
        with (out / "results.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        log("DONE" if "error" not in r else "FAILED")
        return 0 if "error" not in r else 1

    names = args.slice or list(known)
    scores, failures = {}, 0
    for name in names:
        gold = {r["header"]["source"]["clause"]: r["facts"] for r in signed_rules(known[name])}
        clauses = sorted(gold)[: args.limit or None]
        log(f"slice {name}: {len(clauses)} signed clauses")
        tp = fp = fn = exact = 0
        for cid in clauses:
            r = run_one(name, cid, out)
            failures += "error" in r
            got = {norm(f["fact"]) for f in r.get("accepted", [])}
            want = {norm(f) for f in gold[cid]}
            r["missing"], r["extra"] = sorted(want - got), sorted(got - want)
            tp, fp, fn = tp + len(got & want), fp + len(got - want), fn + len(want - got)
            exact += got == want
            with (out / "results.jsonl").open("a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        scores[name] = {"clauses": len(clauses), "exact": exact, "tp": tp, "fp": fp, "fn": fn,
                        "precision": round(tp / (tp + fp), 3) if tp + fp else 0.0,
                        "recall": round(tp / (tp + fn), 3) if tp + fn else 0.0}
        log(f"slice {name}: precision {scores[name]['precision']:.0%}, recall {scores[name]['recall']:.0%}, "
            f"{exact}/{len(clauses)} clauses exact")
    (out / "scores.json").write_text(json.dumps(scores, indent=1) + "\n", encoding="utf-8")
    log(f"DONE, {failures} failed calls" if failures == 0 else f"FAILED: {failures} calls failed")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
