"""laws: the command line for laws-lean, one command per view.

    tools/laws corpus [--verify] [--rebuild]   Corpus: the documents, versions and sources; --verify checks the raw
                                               files and the extracted text against corpus.lock; --rebuild re-extracts
    tools/laws provisions                      Provisions: the reference graph, with dangling references and cycles
    tools/laws classify                        Classify: each provision's kind and status
    tools/laws encode [--write]                Encode: validate every .rule file; check (or rewrite) the Lean data
    tools/laws run [--id ID]                   Run: Lean, Z3, clingo and Catala on the chapter, then the findings, into runs/<id>/
    tools/laws report [--run ID] [--out DIR]   Report: the static report for a run (default the latest) into
                                               reports/published/<id>/
    tools/laws all [--rebuild]                 corpus --verify, encode, run and report, stopping at the first failure

`run` and `all` log timestamped lines to runs/<id>/laws.log and the screen; the first line names the log
and the last is DONE or FAILED. Exit 0 on success, 1 when a step fails, 2 on bad input.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
PUBLISHED = ROOT / "reports/published"
PY = sys.executable
HEARTBEAT = 30
TIMEOUTS = {"lean": 3600, "z3": 1800, "clingo": 900, "catala": 1800, "extract": 1800, "verify": 600, "findings": 1800, "git": 30}
LOG: Path | None = None


def log(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} laws: {msg}"
    print(line, file=sys.stderr, flush=True)
    if LOG:
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return p.name


def git(*args: str) -> str:
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUTS["git"])
    return p.stdout.strip() if p.returncode == 0 else ""


def repo_url() -> str | None:
    u = git("remote", "get-url", "origin")
    if u.startswith("git@github.com:"):
        u = "https://github.com/" + u.split(":", 1)[1]
    return u.removesuffix(".git") if u.startswith("https://github.com/") else None


def call(name: str, cmd: list[str], timeout: int, out: Path | None = None) -> int:
    """Run one external command, logging start, a line every HEARTBEAT seconds while waiting, and the end."""
    log(f"{name}: start: {' '.join(c if not c.startswith(str(ROOT)) else rel(Path(c)) for c in cmd)}")
    t0 = time.monotonic()
    sink = (out or Path(os.devnull)).open("w", encoding="utf-8")
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    with sink:
        p = subprocess.Popen(cmd, cwd=ROOT, stdout=sink, stderr=subprocess.STDOUT if out else subprocess.DEVNULL, env=env)
        last = t0
        while p.poll() is None:
            now = time.monotonic()
            if now - t0 > timeout:
                p.kill()
                p.wait()
                log(f"{name}: FAILED: timed out after {timeout}s; killed it, nothing else changed")
                return 124
            if now - last >= HEARTBEAT:
                log(f"{name}: waiting ({int(now - t0)}s)")
                last = now
            time.sleep(0.5)
    log(f"{name}: end: exit {p.returncode} in {time.monotonic() - t0:.1f}s")
    return p.returncode


# --- views ---------------------------------------------------------------------------------------
def lock() -> list[dict]:
    from app.report.static import lock_entries
    return lock_entries()


def verify_text() -> list[str]:
    """Problems with the extracted clause text against corpus.lock (missing or a different checksum)."""
    bad = []
    for e in lock():
        p = ROOT / e["path"]
        if not p.is_file():
            bad.append(f"missing: {e['path']}")
        elif hashlib.sha256(p.read_bytes()).hexdigest() != e["sha256"]:
            bad.append(f"differs from corpus.lock: {e['path']}")
    return bad


def corpus(a) -> int:
    for e in lock():
        print(f"{e['doc']:48} {e['lang']:3} {e['clauses']:5} clauses  as of {e.get('as_of', '?')}")
    if getattr(a, "amendments", False):
        from app.corpus.amendments import analyze_corpus_scale

        scale = analyze_corpus_scale()
        print("\nEncoding coverage (authoritative Nepali corpus):")
        for c in scale["coverage"]:
            sl = ", ".join(c["drafting_slices"]) or "—"
            print(f"  {c['doc']:44} {c['encoded_clauses']:4}/{c['total_clauses']:<4} ({c['coverage_pct']:4.1f}%)  "
                  f"rules={c['rule_files']} (formal={c['formal']}, llm={c['llm_suggested']})  slices=[{sl}]")
        print("\nVersion / amendment diffs:")
        for d in scale["version_diffs"]:
            print(f"  {d['doc']} ({d['lang']}): {d['from_version']} -> {d['to_version']} | "
                  f"+{len(d['clauses_added'])} -{len(d['clauses_removed'])} ~{len(d['clauses_changed'])} clauses, "
                  f"{len(d['rule_diffs'])} encoded clauses changed")
        if scale["translation_lags"]:
            print("\nTranslation version lag:")
            for lag in scale["translation_lags"]:
                print(f"  {lag['doc']}: ne={lag['ne_as_of']} vs en={lag['en_as_of']}")
    if not (a.verify or a.rebuild):
        return 0
    return 0 if ingest(a.rebuild) else 1


def ingest(rebuild: bool) -> bool:
    rc = call("raw files", [PY, str(ROOT / "tools/corpus.py"), "verify"], TIMEOUTS["verify"])
    if rc:
        log("raw files: missing or different; `python3 tools/corpus.py fetch` restores them from the public register")
        return False
    tracked = [ROOT / "data/corpus/np/corpus.lock", ROOT / "data/corpus/np/refgraph.json", *sorted((ROOT / "data/corpus/np/lock.d").glob("*.toml"))]
    before = {p: p.read_bytes() for p in tracked if p.exists()}
    if rebuild:
        for m in ("constitution", "acts", "fiscal"):
            if call(f"extract {m}", [PY, "-m", f"app.corpus.{m}"], TIMEOUTS["extract"]):
                return False
    bad = verify_text()
    for b in bad:
        log(f"clause text: {b}")
    if bad:
        log("clause text: rebuild it with `tools/laws corpus --rebuild`")
        return False
    if call("reference graph", [PY, "-m", "app.corpus.graph"], TIMEOUTS["verify"]) not in (0,):
        return False
    changed = [rel(p) for p in tracked if p.exists() and before.get(p) != p.read_bytes()]
    if changed:
        log(f"corpus: the rebuild changed {', '.join(changed)}: clause IDs or text moved; review the diff before reporting")
        return False
    log(f"corpus: {len(lock())} documents match corpus.lock; reference graph unchanged")
    return True


def provisions(a) -> int:
    G = json.loads((ROOT / "data/corpus/np/refgraph.json").read_text(encoding="utf-8"))
    print(f"{G['edges']} cross-references, {G['resolved']} resolved, {len(G['out_of_scope'])} outside the extracted text, "
          f"{len(G['dangling'])} dangling, {len(G['unresolved'])} unresolved, {len(G['cycles'])} cycles")
    short = lambda s: s.replace("data/corpus/np/", "").replace(".jsonl", "")
    for d in G["dangling"]:
        print("dangling:", short(json.dumps(d, ensure_ascii=False)))
    for u in G["unresolved"]:
        print(f"unresolved: {short(u['from'])} cites {u['ref']}")
    for c in G["cycles"]:
        print("cycle:", " <-> ".join(short(x) for x in c))
    return 2 if G["dangling"] else 0


def classify(a) -> int:
    from app.report.findings import rule_files
    kinds: dict[str, Counter] = {}
    for rf in rule_files().values():
        kinds.setdefault(rf.header.get("kind", "-"), Counter())[rf.status] += 1
    for k, c in sorted(kinds.items()):
        print(f"{k:22} " + ", ".join(f"{s} {n}" for s, n in sorted(c.items())))
    print("kinds are set in each .rule file and checked at sign-off; there is no automatic classifier yet")
    return 0


def encode(a) -> bool:
    from app.rulespec.validate import has_errors, load_corpus
    from app.rulesolve import lean_gen
    from app.translate.review import scan_queue

    if getattr(a, "draft", None):
        from app.translate import __main__ as translate_cli

        targv = ["dual", "--slice", a.draft]
        if getattr(a, "clause", None):
            targv += ["--clause", a.clause]
        if getattr(a, "limit", 0):
            targv += ["--limit", str(a.limit)]
        if getattr(a, "workers", 1) > 1:
            targv += ["--workers", str(a.workers)]
        if getattr(a, "primary", None):
            targv += ["--primary", a.primary]
        if getattr(a, "secondary", None):
            targv += ["--secondary", a.secondary]
        if getattr(a, "out", None):
            targv += ["--out", str(a.out)]
        return translate_cli.main(targv) == 0

    if getattr(a, "dyadic", None) is not None:
        from app.rulespec.encoding import compare_encodings, to_dyadic
        from app.rulespec.parser import dump

        files, issues = load_corpus(ROOT / "data/rules/np")
        if has_errors(issues) or not files:
            log("encode: FAILED: invalid .rule files")
            return False
        deontic = [f for f in files if f.encoding == "deontic"]
        twins = [to_dyadic(f) for f in deontic]
        if a.dyadic != "-":
            out_dir = Path(a.dyadic)
            out_dir.mkdir(parents=True, exist_ok=True)
            for orig, twin in zip(deontic, twins):
                rel_p = orig.path.relative_to(ROOT / "data/rules/np") if orig.path else Path(f"{orig.id}.rule")
                dest = out_dir / rel_p
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(dump(twin), encoding="utf-8")
            log(f"encode: wrote {len(twins)} dyadic rule files to {rel(out_dir)}")
        divs = compare_encodings(deontic + twins)
        log(f"encode: dyadic check: {len(twins)} deontic/dyadic pairs compared, {len(divs)} divergences")
        return len(divs) == 0

    files, issues = load_corpus(ROOT / "data/rules/np")
    for i in issues:
        log(f"encode: {i}")
    if has_errors(issues) or not files:
        log("encode: FAILED: invalid .rule files")
        return False
    q = scan_queue([ROOT / "data/rules/np"])
    c = q["counts"]
    stale = [s for s, (gen, path) in lean_gen.TARGETS.items() if path.read_text(encoding="utf-8") != gen()]
    if stale and getattr(a, "write", False):
        for s in stale:
            gen, path = lean_gen.TARGETS[s]
            path.write_text(gen(), encoding="utf-8")
            log(f"encode: wrote {rel(path)}")
        stale = []
    log(
        f"encode: {len(files)} .rule files valid (formal={c['formal']}, llm-suggested={c['llm-suggested']}); Lean data "
        + ("current" if not stale else f"stale for {', '.join(stale)} (run with --write)")
    )
    if getattr(a, "queue", False):
        for item in q["pending"]:
            print(f"[{item['status']}] {item['id']} ({item['clause']}) model={item['model']} -> {rel(Path(item['path']))}")
    return not stale


def new_run_id() -> str:
    dirty = "-dirty" if git("status", "--porcelain", "--untracked-files=no") else ""
    return time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-" + (git("rev-parse", "--short", "HEAD") or "nogit") + dirty


def start_run(run_id: str | None) -> tuple[Path, dict]:
    global LOG
    rid = run_id or new_run_id()
    d = RUNS / rid
    d.mkdir(parents=True, exist_ok=True)
    LOG = d / "laws.log"
    log(f"log file: {rel(LOG)}")
    meta = {"run_id": rid, "commit": git("rev-parse", "--short", "HEAD"), "commit_full": git("rev-parse", "HEAD"),
            "dirty": rid.endswith("-dirty"), "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "steps": []}
    return d, meta


def step(meta: dict, d: Path, name: str, ok: bool, result: str, t0: float, rc: int | None = None) -> bool:
    meta["steps"].append({"name": name, "result": result, "rc": rc if rc is not None else (0 if ok else 1),
                          "seconds": round(time.monotonic() - t0, 1)})
    (d / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return ok


def run_checks(d: Path, meta: dict) -> bool:
    for name, args in (("lean", []), ("z3", ["--no-build", "--log", str(d / "z3.log")]),
                       ("clingo", ["--no-build", "--log", str(d / "clingo.log")]),
                       ("catala", ["--no-build", "--log", str(d / "catala.log")])):
        t0 = time.monotonic()
        out = d / f"{name}.json"
        out.unlink(missing_ok=True)
        rc = call(name, [PY, "-m", "app.rulesolve", name, "--summary", str(out), *args], TIMEOUTS[name], d / f"{name}.out")
        if name == "catala" and rc == 2 and not out.exists():
            log("catala: skipped: catala and clerk are not installed (opam switch `catala`)")
            step(meta, d, name, True, "skipped: not installed", t0, rc)
            continue
        if not out.exists():
            log(f"{name}: FAILED: no summary (exit {rc}); its output is in {rel(d / f'{name}.out')}")
            step(meta, d, name, False, "failed: no summary", t0, rc)
            return False
        step(meta, d, name, True, "all checks pass" if rc == 0 else "ran; reports problems (see below)", t0, rc)
    t0 = time.monotonic()
    log("findings: start: Lean, Z3, clingo and Catala findings on the chapter, labelled from the sign-offs")
    try:
        from app.report.findings import collect
        F = collect()
    except Exception as exc:  # noqa: BLE001 - the step's failure is reported and the run stops
        log(f"findings: FAILED: {type(exc).__name__}: {exc}")
        return step(meta, d, "findings", False, f"failed: {type(exc).__name__}", t0)
    (d / "findings.json").write_text(json.dumps(F, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    n = Counter(f["label"] for f in F["findings"])
    msg = f"{len(F['findings'])} findings: {n['genuine']} genuine, {n['not yet labelled']} not yet labelled, {n['false']} dismissed"
    log(f"findings: end: {msg}")
    return step(meta, d, "findings", True, msg, t0)


def latest_run() -> Path | None:
    runs = sorted(p for p in RUNS.glob("*/findings.json"))
    return runs[-1].parent if runs else None


def make_report(d: Path, out: Path | None, quiet: bool = False) -> Path:
    from app.report.static import write
    out = out or PUBLISHED / d.name
    for p in write(d, out, repo_url()):
        if not quiet:
            log(f"report: wrote {rel(p)}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="laws", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("corpus", help="documents, versions and sources")
    p.add_argument("--verify", action="store_true", help="check raw files and extracted text against corpus.lock")
    p.add_argument("--rebuild", action="store_true", help="re-extract the clause text from the raw files, then verify")
    p.add_argument("--amendments", action="store_true", help="show encoding coverage, pinned version diffs, and translation lag")
    sub.add_parser("provisions", help="the reference graph")
    sub.add_parser("classify", help="each provision's kind and status")
    p = sub.add_parser("encode", help="validate the .rule files, check Lean data, or run two-reader drafting")
    p.add_argument("--write", action="store_true", help="rewrite stale Lean data")
    p.add_argument("--queue", action="store_true", help="list pending llm-suggested/draft rules")
    p.add_argument("--dyadic", nargs="?", const="-", metavar="OUTDIR",
                   help="derive dyadic twins and run compare_encodings (optionally writing to OUTDIR)")
    p.add_argument("--draft", metavar="SLICE", help="draft a slice with two-reader app.translate dual")
    p.add_argument("--clause", help="single clause ID when using --draft")
    p.add_argument("--limit", type=int, default=0, help="max clauses when using --draft")
    p.add_argument("--workers", type=int, default=1, help="parallel workers when using --draft")
    p.add_argument("--primary", help="primary reader spec for --draft (default agy:gemini-4-neon-low)")
    p.add_argument("--secondary", help="secondary reader spec for --draft (default agy:claude-sonnet-5-5-low)")
    p.add_argument("--out", type=Path, help="output directory for --draft")
    p = sub.add_parser("run", help="run every checker and collect the findings")
    p.add_argument("--id", help="run id (default: UTC time and commit)")
    p = sub.add_parser("argue", help="build Phase 2 argument map and encoding/reading divergence analysis")
    p.add_argument("--run", help="run id under runs/ (default: latest with findings.json)")
    p.add_argument("--out", type=Path, help="write arguments JSON to this file")
    p.add_argument("--draft-counter", metavar="FINDING_ID", help="draft an llm-suggested counter-argument for one finding")
    p.add_argument("--reader", help="reader spec for --draft-counter (default agy:gemini-4-neon-low)")
    p = sub.add_parser("report", help="write the static report for a run")
    p.add_argument("--run", help="run id under runs/ (default: the latest with findings)")
    p.add_argument("--out", type=Path, help="output folder (default: reports/published/<run id>/)")
    p = sub.add_parser("all", help="corpus --verify, encode, run, report")
    p.add_argument("--rebuild", action="store_true", help="re-extract the clause text first")
    p.add_argument("--id", help="run id")
    a = ap.parse_args(argv)

    if a.cmd == "corpus":
        return corpus(a)
    if a.cmd == "provisions":
        return provisions(a)
    if a.cmd == "classify":
        return classify(a)
    if a.cmd == "encode":
        return 0 if encode(a) else 1
    if a.cmd == "argue":
        from app.argue import __main__ as argue_cli

        aargv = []
        if a.run:
            aargv += ["--run", a.run]
        if a.out:
            aargv += ["--out", str(a.out)]
        if a.draft_counter:
            aargv += ["--draft-counter", a.draft_counter]
        if a.reader:
            aargv += ["--reader", a.reader]
        return argue_cli.main(aargv)
    if a.cmd == "report":
        d = RUNS / a.run if a.run else latest_run()
        if not d or not (d / "findings.json").exists():
            print("no run with findings; `tools/laws run` first", file=sys.stderr)
            return 2
        print(rel(make_report(d, a.out)) + "/index.html")
        return 0

    d, meta = start_run(a.id)
    T = time.monotonic()
    ok = True
    if a.cmd == "all":
        t0 = time.monotonic()
        ok = ingest(a.rebuild)
        step(meta, d, "corpus", ok, "raw files, clause text and reference graph match corpus.lock" if ok else "failed (see the log)", t0)
        if ok:
            t0 = time.monotonic()
            ok = encode(a)
            step(meta, d, "encode", ok, ".rule files valid; Lean data current" if ok else "failed (see the log)", t0)
    if ok:
        ok = run_checks(d, meta)
    if ok and a.cmd == "all":
        t0 = time.monotonic()
        out = make_report(d, None)
        step(meta, d, "report", True, f"{rel(out)}/index.html", t0)
        make_report(d, None, quiet=True)  # again, so run.html lists the report step
    if not ok:
        failed = meta["steps"][-1]["name"] if meta["steps"] else "start"
        log(f"FAILED at {failed} after {time.monotonic() - T:.0f}s; outputs so far are in {rel(d)}")
        return 1
    log(f"DONE in {time.monotonic() - T:.0f}s: {rel(d)}" + (f"; report {rel(PUBLISHED / d.name)}/index.html" if a.cmd == "all" else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
