"""Drafting step CLI.

  python -m app.translate draft --slice f1 --clause s7.2 [--backend ...] [--out DIR]
      Draft one clause; write <id>.rule (status llm-suggested) and print accepted and rejected facts.

  python -m app.translate dual --slice f1 [--clause s7.2 | --limit N] [--primary ...] [--secondary ...] [--out DIR]
      Draft with two independent readers, write agreed facts + commented disagreements to <id>.rule,
      and produce a review queue (queue.json and queue.md).

  python -m app.translate eval [--slice NAME ...] [--limit N] [--workers N] [--out DIR]
      The gold-set measurement: redraft every signed rule's clause (that clause never appears as an
      example) and score the accepted facts against the signed ones, per slice and overall.

  python -m app.translate promote RULE.rule --by NAME --note NOTE [--dest PATH]
      Verify [source] against the extracted corpus and promote an llm-suggested rule to formal.

  python -m app.translate dismiss RULE.rule --by NAME --reason REASON [--dest PATH]
      Mark an llm-suggested rule as dismissed with a recorded reason.

  python -m app.translate queue [PATH ...]
      Count rule statuses and list pending llm-suggested/draft rules (default: data/rules/np).

Output goes to runs/translate-<UTC time>/ (gitignored: drafts quote clause text): translate.log,
drafts/*.rule, results.jsonl and, for eval, scores.json.
"""

import argparse
import concurrent.futures
import json
import re
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from app.translate.draft import BACKENDS, ROOT, ModelError, draft, signed_rules, slices
from app.translate.review import (
    DEFAULT_PRIMARY,
    DEFAULT_SECONDARY,
    ReviewError,
    dismiss_rule,
    dual_draft,
    make_ask,
    promote_rule,
    render_queue_markdown,
    scan_queue,
)

LOG: Path | None = None
_LOCK = threading.Lock()


def log(msg: str) -> None:
    line = f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {msg}"
    with _LOCK:
        print(line, flush=True)
        if LOG:
            with LOG.open("a", encoding="utf-8") as f:
                f.write(line + "\n")


def norm(fact: str) -> str:
    return re.sub(r"\s+", "", fact).lower()


def run_one(name: str, cid: str, out: Path, backend: str = "claude", *,
            model: str | None = None, effort: str | None = None, timeout: int = 600) -> dict:
    t0 = time.time()
    fn = BACKENDS[backend]
    try:
        d = draft(name, cid, ask=lambda p: fn(p, timeout=timeout, log=log, model=model, effort=effort))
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


def _load_resumed(path: Path) -> dict[tuple[str, str], dict]:
    done: dict[tuple[str, str], dict] = {}
    if not path.exists():
        return done
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if "error" not in r and "slice" in r and "clause" in r:
            done[(r["slice"], r["clause"])] = r
    return done


def main(argv: list[str] | None = None) -> int:
    global LOG
    ap = argparse.ArgumentParser(prog="python -m app.translate")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("draft")
    a1.add_argument("--slice", required=True)
    a1.add_argument("--clause", required=True)
    a2 = sub.add_parser("eval")
    a2.add_argument("--slice", action="append")
    a2.add_argument("--limit", type=int, default=0)
    a2.add_argument("--workers", type=int, default=1, help="parallel clause workers (default 1)")
    a2.add_argument("--resume", action="store_true", help="reuse non-error rows already in results.jsonl")
    for a in (a1, a2):
        a.add_argument("--backend", choices=sorted(BACKENDS), default="claude",
                       help="CLI backend: claude, codex, agy, grok or pi")
        a.add_argument("--model", default=None, help="model ID override for the chosen backend")
        a.add_argument("--effort", default=None, help="reasoning/thinking effort override (e.g. off, low, medium, high)")
        a.add_argument("--timeout", type=int, default=600, help="per-clause timeout in seconds (default 600)")
        a.add_argument("--out", default=str(ROOT / "runs" / ("translate-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))))

    a3 = sub.add_parser("dual")
    a3.add_argument("--slice", required=True)
    a3.add_argument("--clause", default=None, help="draft one clause; omit to run all signed clauses in the slice")
    a3.add_argument("--limit", type=int, default=0)
    a3.add_argument("--workers", type=int, default=1, help="parallel clause workers (default 1)")
    a3.add_argument("--primary", default=DEFAULT_PRIMARY, help=f"primary reader spec (default {DEFAULT_PRIMARY})")
    a3.add_argument("--secondary", default=DEFAULT_SECONDARY, help=f"secondary reader spec (default {DEFAULT_SECONDARY})")
    a3.add_argument("--timeout", type=int, default=600, help="per-clause timeout in seconds (default 600)")
    a3.add_argument("--out", default=str(ROOT / "runs" / ("translate-dual-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))))

    a4 = sub.add_parser("promote")
    a4.add_argument("rule", type=Path)
    a4.add_argument("--by", required=True, help="human reviewer name")
    a4.add_argument("--note", required=True, help="sign-off note or reference")
    a4.add_argument("--dest", type=Path, default=None, help="destination .rule path (default: update in place)")
    a4.add_argument("--date", default=None, help="sign-off date YYYY-MM-DD (default: today)")
    a4.add_argument("--skip-corpus-check", action="store_true", help="skip extracted corpus span verification")

    a5 = sub.add_parser("dismiss")
    a5.add_argument("rule", type=Path)
    a5.add_argument("--by", required=True, help="human reviewer name")
    a5.add_argument("--reason", required=True, help="reason for dismissing the draft")
    a5.add_argument("--dest", type=Path, default=None, help="destination .rule path (default: update in place)")
    a5.add_argument("--date", default=None, help="sign-off date YYYY-MM-DD (default: today)")

    a6 = sub.add_parser("queue")
    a6.add_argument("paths", nargs="*", type=Path)
    a6.add_argument("--json", action="store_true", dest="as_json")

    args = ap.parse_args(argv)

    if args.cmd == "promote":
        try:
            written = promote_rule(
                args.rule,
                by=args.by,
                note=args.note,
                dest=args.dest,
                signoff_date=args.date,
                check_corpus=not args.skip_corpus_check,
            )
        except ReviewError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        print(f"promoted -> {written}")
        return 0

    if args.cmd == "dismiss":
        try:
            written = dismiss_rule(
                args.rule,
                by=args.by,
                reason=args.reason,
                dest=args.dest,
                signoff_date=args.date,
            )
        except ReviewError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        print(f"dismissed -> {written}")
        return 0

    if args.cmd == "queue":
        targets = args.paths or [ROOT / "data/rules/np"]
        report = scan_queue(targets)
        if args.as_json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            c = report["counts"]
            print(
                f"total={report['total']} formal={c['formal']} llm-suggested={c['llm-suggested']} "
                f"draft={c['draft']} dismissed={c['dismissed']}"
            )
            for item in report["pending"]:
                note = f" | {item['notes']}" if item["notes"] else ""
                print(f"  [{item['status']}] {item['id']} ({item['clause']}) model={item['model']}{note} -> {item['path']}")
        return 0

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    LOG = out / "translate.log"
    log(f"log: {LOG}")
    known = slices()

    if args.cmd == "dual":
        if args.slice not in known:
            log(f"unknown slice {args.slice!r}; known: {', '.join(known)}")
            return 2
        log(f"dual: primary={args.primary} secondary={args.secondary}")
        try:
            p_ask = make_ask(args.primary, timeout=args.timeout, log=log)
            s_ask = make_ask(args.secondary, timeout=args.timeout, log=log)
        except ValueError as exc:
            log(f"FAILED: {exc}")
            return 2

        if args.clause:
            clauses = [args.clause]
        else:
            gold = {r["header"]["source"]["clause"] for r in signed_rules(known[args.slice])}
            pool = sorted(gold) if gold else list(known[args.slice].get("clauses", []))
            clauses = pool[: args.limit or None]

        records: list[dict] = []
        failures = 0
        workers = max(1, args.workers)

        def _dual_one(cid: str) -> dict:
            t0 = time.time()
            try:
                dd = dual_draft(args.slice, cid, p_ask, s_ask, parallel=(workers == 1), log=log)
            except (ModelError, KeyError, json.JSONDecodeError) as exc:
                log(f"  {args.slice} {cid}: FAILED {exc}")
                return {"slice": args.slice, "clause": cid, "error": str(exc), "needs_review": True,
                        "agreed": [], "primary_only": [], "secondary_only": [],
                        "primary_model": args.primary, "secondary_model": args.secondary,
                        "secs": round(time.time() - t0, 1)}
            if dd.text:
                path = out / "drafts" / f"{args.slice.replace('/', '_')}_{cid}.rule"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(dd.text, encoding="utf-8")
            rec = dd.to_record()
            rec["secs"] = round(time.time() - t0, 1)
            tag = "REVIEW" if dd.needs_review else "AGREED"
            log(
                f"  {args.slice} {cid}: {tag} ({len(dd.agreed)} agreed, "
                f"{len(dd.primary_only)} primary-only, {len(dd.secondary_only)} secondary-only, {rec['secs']:.0f}s)"
            )
            return rec

        if workers == 1:
            records = [_dual_one(cid) for cid in clauses]
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                by_cid = {}
                futs = {pool.submit(_dual_one, cid): cid for cid in clauses}
                for fut in concurrent.futures.as_completed(futs):
                    r = fut.result()
                    by_cid[r["clause"]] = r
                records = [by_cid[cid] for cid in clauses]

        failures = sum("error" in r for r in records)
        (out / "queue.json").write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (out / "queue.md").write_text(render_queue_markdown(records), encoding="utf-8")
        flagged = sum(bool(r.get("needs_review")) for r in records)
        log(f"DONE: {len(records)} clauses, {flagged} flagged for review, {failures} failed calls")
        return 0 if failures == 0 else 1

    log(f"backend: {args.backend} model={args.model or 'default'} effort={args.effort or 'default'}")

    if args.cmd == "draft":
        if args.slice not in known:
            log(f"unknown slice {args.slice!r}; known: {', '.join(known)}")
            return 2
        r = run_one(args.slice, args.clause, out, args.backend,
                    model=args.model, effort=args.effort, timeout=args.timeout)
        with (out / "results.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        log("DONE" if "error" not in r else "FAILED")
        return 0 if "error" not in r else 1

    names = args.slice or list(known)
    workers = max(1, args.workers)
    results_path = out / "results.jsonl"
    resumed = _load_resumed(results_path) if args.resume else {}
    if resumed:
        log(f"resuming: {len(resumed)} clauses already completed")

    scores, failures = {}, 0
    for name in names:
        gold = {r["header"]["source"]["clause"]: r["facts"] for r in signed_rules(known[name])}
        clauses = sorted(gold)[: args.limit or None]
        log(f"slice {name}: {len(clauses)} signed clauses (workers={workers})")

        def _work(cid: str) -> tuple[str, dict, bool]:
            if (name, cid) in resumed:
                return cid, resumed[(name, cid)], True
            r = run_one(name, cid, out, args.backend,
                        model=args.model, effort=args.effort, timeout=args.timeout)
            got = {norm(f["fact"]) for f in r.get("accepted", [])}
            want = {norm(f) for f in gold[cid]}
            r["missing"], r["extra"] = sorted(want - got), sorted(got - want)
            with _LOCK:
                with results_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            return cid, r, False

        by_cid: dict[str, dict] = {}
        if workers == 1:
            for cid in clauses:
                _, r, _ = _work(cid)
                by_cid[cid] = r
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                futs = [pool.submit(_work, cid) for cid in clauses]
                for fut in concurrent.futures.as_completed(futs):
                    cid, r, _ = fut.result()
                    by_cid[cid] = r

        tp = fp = fn = exact = 0
        for cid in clauses:
            r = by_cid[cid]
            failures += "error" in r
            got = {norm(f["fact"]) for f in r.get("accepted", [])}
            want = {norm(f) for f in gold[cid]}
            tp, fp, fn = tp + len(got & want), fp + len(got - want), fn + len(want - got)
            exact += got == want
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
