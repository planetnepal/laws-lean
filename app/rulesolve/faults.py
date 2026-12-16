"""The seeded-fault suite: plant each fault of tests/seeded-faults/np/faults.toml in a scratch copy
of the repo's inputs and see which checkers catch it.

    python -m app.rulesolve faults                         # every fault, every checker
    python -m app.rulesolve faults --only C-fault-3 F2-fault-1 --checkers clingo z3
    python -m app.rulesolve faults --report tests/seeded-faults/np/results.md

For each fault (and first for the unedited inputs, which must come out clean) the runner copies app/,
data/rules/ and the signed cases into a workspace, applies the fault's edits, and runs:

  validator  app.rulespec.validate.load_corpus on data/rules/np
  lean       Data.lean regenerated from the edited rules, every theorem rebuilt (`lake build LawsLean`),
             the executable rebuilt and every signed case answered
  z3         `python -m app.rulesolve z3 --no-lean`: totality, every signed fiscal case, the properties
             and their cross-check with what the Lean theorems state (F1, F2)
  clingo     `python -m app.rulesolve clingo --no-lean`: every signed C case, C1-C4 against the Lean
             theorems, unprioritised concurrent conflicts (C)

A checker detects a fault when one of its checks that holds on the unedited inputs fails. Each
detection says what kind of result it rests on: a witness (a concrete input, case or atom showing
the fault; for Lean, `decide` evaluating the statement to false), a proof that no longer goes
through (Lean, no input given), or an unknown / timeout result. A check that still holds is a proof
for all inputs (Lean theorems, Z3 unsat), or exhaustive over the finite data (clingo).
Recall is reported per checker over the faults in its slices, with the counts. Exit code 0 when
every checker's recall is at least --min-recall (default 0.9), 1 when not, 2 on a broken fault or a
baseline that is not clean.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib

from app.rulesolve import z3_common

ROOT = Path(__file__).resolve().parents[2]
FAULTS = ROOT / "tests/seeded-faults/np/faults.toml"
LOG = ROOT / "app/rulesolve/.runs/faults/faults.log"
OUT = ROOT / "app/rulesolve/.runs/faults/summary.json"
CHECKERS = ["validator", "lean", "z3", "clingo"]
SLICES = {"validator": {"C", "F1", "F2"}, "lean": {"C", "F1", "F2"}, "z3": {"F1", "F2"}, "clingo": {"C"}}
COPY = ["app", "data/rules", "experiments/method-pilot/cases"]
SKIP = {".runs", "__pycache__", ".pytest_cache"}
PY = sys.executable


def log(msg: str) -> None:
    z3_common.log(msg, tag="faults")


def load(path: Path = FAULTS) -> list[dict]:
    faults = tomllib.loads(path.read_text(encoding="utf-8"))["fault"]
    ids = [f["id"] for f in faults]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate fault ids")
    return faults


# --- workspace -----------------------------------------------------------------------------------
def _clone(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    flag = ["-c"] if sys.platform == "darwin" else ["--reflink=auto"]
    p = subprocess.run(["cp", *flag, "-R", str(src), str(dst)], capture_output=True, text=True, timeout=600)
    if p.returncode:
        shutil.copytree(src, dst, symlinks=True)


def _copy_tree(src: Path, dst: Path) -> None:
    """Copy `src` to `dst`, leaving out run logs and caches (the Lean build cache is kept)."""
    if src.is_file():
        _clone(src, dst)
        return
    dst.mkdir(parents=True, exist_ok=True)
    for child in src.iterdir():
        if child.name in SKIP:
            continue
        if child.is_dir() and any((child / s).exists() for s in SKIP) and child.name != "lean":
            _copy_tree(child, dst / child.name)
        else:
            _clone(child, dst / child.name)


def workspace(base: Path) -> Path:
    ws = Path(tempfile.mkdtemp(prefix="ws-", dir=base))
    for rel in COPY:
        _copy_tree(ROOT / rel, ws / rel)
    return ws


def apply(fault: dict, ws: Path) -> list[str]:
    """Apply the fault's edits in the workspace; returns the edited paths. Raises on a broken edit."""
    paths = []
    for e in fault.get("edit", []):
        p = ws / e["path"]
        if e.get("delete"):
            if not p.exists():
                raise ValueError(f"{fault['id']}: {e['path']} does not exist")
            p.unlink()
        elif "text" in e:
            if p.exists():
                raise ValueError(f"{fault['id']}: {e['path']} already exists")
            p.write_text(e["text"], encoding="utf-8")
        else:
            text = p.read_text(encoding="utf-8")
            n = text.count(e["find"])
            if n != 1:
                raise ValueError(f"{fault['id']}: `find` occurs {n} times in {e['path']}: {e['find'][:80]!r}")
            p.write_text(text.replace(e["find"], e["replace"]), encoding="utf-8")
        paths.append(e["path"])
    return paths


def _run(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                              env={**_env(), "PYTHONPATH": str(cwd)})
    except subprocess.TimeoutExpired as exc:
        return subprocess.CompletedProcess(cmd, -9, exc.stdout or "", f"timeout after {timeout}s")


def _env() -> dict:
    import os
    return dict(os.environ)


# --- the checkers ----------------------------------------------------------------------------------
def _property(theorem: str) -> str:
    m = re.match(r"(c[1-4]|f1[abc]|f2[a-g])", theorem.rsplit(".", 1)[-1])
    if not m:
        return "data check"
    p = m.group(1)
    return p[0].upper() + p[1:]


def check_validator(ws: Path) -> dict:
    from app.rulespec.validate import load_corpus
    _, issues = load_corpus(ws / "data/rules/np")
    errs = [str(i) for i in issues if i.severity == "error"]
    return {"detections": [{"check": "validator", "name": e, "kind": "rejected"} for e in errs],
            "holds": "every .rule file valid"}


_DECL = re.compile(r"^\s*(?:@\[[^\]]*\]\s*)?(?:private\s+|protected\s+)?(?:theorem|lemma|def|example|instance|abbrev)\s+([^\s:({]+)")


def _decl_at(path: Path, line: int) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()[:line]
    ns = next((m.group(1) for ln in reversed(lines) if (m := re.match(r"^namespace (\S+)", ln))), "")
    for ln in reversed(lines):
        m = _DECL.match(ln)
        if m:
            return f"{ns}.{m.group(1)}" if ns else m.group(1)
    return f"{path.name}:{line}"


def check_lean(ws: Path, edited: list[str], timeout: int) -> dict:
    lean = ws / "app/rulesolve/lean"
    out = {"detections": [], "holds": "every theorem proved for all inputs; every signed case answered as expected"}
    p = _run([PY, "-m", "app.rulesolve.lean_gen"], ws, 300)
    if p.returncode:
        out["detections"].append({"check": "generator", "name": (p.stderr.strip().splitlines() or ["?"])[-1], "kind": "rejected"})
        return out
    p = _run(["zsh", "-lc", "lake build LawsLean"], lean, timeout)
    text = p.stdout + p.stderr
    if p.returncode == -9:
        out["detections"].append({"check": "property", "name": "lake build LawsLean", "kind": "timeout"})
    failed: dict[str, dict] = {}
    for m in re.finditer(r"^error: (LawsLean/\S+?\.lean):(\d+):\d+: (.*(?:\n(?!error:|✖|⚠|info:|warning:|trace:|Some required).*)*)", text, re.M):
        rel, line, msg = m.group(1), int(m.group(2)), m.group(3)
        if not re.search(r"/(Props|PropsFY8384)\.lean$", rel):
            # the model or the generated data does not compile
            src = "app/rulesolve/lean/" + rel
            if src in edited:
                raise ValueError(f"the fault's own Lean edit does not compile: {rel}:{line}: {msg[:200]}")
            out["detections"].append({"check": "generator", "name": f"{rel}:{line}: {msg.splitlines()[0][:160]}", "kind": "rejected"})
            continue
        name = _decl_at(lean / rel, line)
        kind = ("witness" if "proved that the proposition" in msg and "is false" in msg
                else "timeout" if re.search(r"timeout|maximum recursion", msg) else "proof failed")
        if name not in failed or (kind == "witness" and failed[name]["kind"] != "witness"):
            failed[name] = {"check": "property", "name": name, "property": _property(name), "kind": kind}
    out["detections"] += sorted(failed.values(), key=lambda d: d["name"])
    unbuilt = sorted(set(re.findall(r"^✖ \[\d+/\d+\] Building (\S+)", text, re.M)))
    if p.returncode and p.returncode != -9 and not out["detections"]:
        out["detections"].append({"check": "property", "name": "lake build LawsLean failed: " + text.strip()[-300:], "kind": "proof failed"})
    out["modules_failed"] = unbuilt
    p = _run(["zsh", "-lc", "lake build lawslean"], lean, timeout)
    if p.returncode:
        out["detections"].append({"check": "generator", "name": "the executable does not build", "kind": "rejected"})
        return out
    res = ws / "lean-cases.json"
    p = _run([PY, "-m", "app.rulesolve.faults", "--lean-cases", str(res)], ws, 600)
    if p.returncode:
        raise RuntimeError(f"Lean cases failed: {p.stderr[-800:]}")
    for w in json.loads(res.read_text(encoding="utf-8")):
        out["detections"].append({"check": "case", "name": w["id"], "readings": w["readings"], "kind": "witness",
                                  "expected": w["expected"], "got": w["got"]})
    return out


def _lean_cases(path: Path) -> int:
    """(inside a workspace) every signed case through the Lean executable as last built."""
    from app.rulesolve import lean_backend as lean
    wrong = [{"id": x.case["id"], "readings": x.entry["readings"], "expected": x.entry["outcome"], "got": x.outcome}
             for x in lean.answer() if x.correct is False]
    path.write_text(json.dumps(wrong, ensure_ascii=False), encoding="utf-8")
    return 0


def _summary(ws: Path, name: str, args: list[str], timeout: int) -> tuple[dict | None, str]:
    s = ws / f"{name}-summary.json"
    p = _run([PY, "-m", "app.rulesolve", name, "--no-lean", "--summary", str(s), "--log", str(ws / f"{name}.log"), *args], ws, timeout)
    if p.returncode == -9:
        return None, "timeout"
    if p.returncode == 2:
        return None, "rejected: " + p.stderr.strip()[-300:]
    if p.returncode not in (0, 1) or not s.exists():
        return None, "crashed: " + p.stderr.strip()[-600:]
    return json.loads(s.read_text(encoding="utf-8")), ""


def _cases(summary: dict) -> list[dict]:
    return [{"check": "case", "name": w["id"], "readings": w["readings"], "kind": "witness",
             "expected": w["expected"], "got": w["got"]} for w in summary["cases"]["wrong"]]


def _cross(cc: dict | None) -> list[dict]:
    if not cc:
        return []
    out = {}
    for d in cc["disagree"]:
        t = d["theorem"]
        out.setdefault(t, {"check": "property", "name": t, "property": _property(t), "kind": "witness", "why": []})["why"].append(d["check"])
    return list(out.values()) + [{"check": "property", "name": t, "property": _property(t), "kind": "rejected", "why": ["no check states it"]}
                                 for t in cc.get("no_claim", [])]


def check_z3(ws: Path, timeout: int) -> dict:
    s, err = _summary(ws, "z3", [], timeout)
    out = {"holds": "totality proved; every property query as before; every signed fiscal case answered as expected"}
    if s is None:
        # a crash is a defect of the checker, not a detection; a refusal (exit 2) or a timeout is reported
        out["detections"] = [] if err.startswith("crashed") else [
            {"check": "checker", "name": err, "kind": "timeout" if err == "timeout" else "rejected"}]
        out["error"] = err if err.startswith("crashed") else None
        return out
    det = []
    for r in s["totality"]["failing"]:
        det.append({"check": "totality", "name": json.dumps({k: r[k] for k in r if k not in ("time_s", "method", "total", "unique")}, default=str)[:300],
                    "kind": "unknown" if r["total"] is None or r["unique"] is None else "witness"})
    det += _cases(s)
    props = s.get("properties") or {}
    det += [{"check": "property", "name": str(k), "kind": "unknown"} for k in props.get("unknown", [])]
    det += _cross(props.get("lean_cross_check"))
    out["detections"] = det
    return out


def check_clingo(ws: Path, timeout: int) -> dict:
    s, err = _summary(ws, "clingo", [], timeout)
    out = {"holds": "C1-C4 as before (exhaustive over the finite data); no unprioritised concurrent conflict; every signed C case as expected"}
    if s is None:
        # a crash is a defect of the checker, not a detection; a refusal (exit 2) or a timeout is reported
        out["detections"] = [] if err.startswith("crashed") else [
            {"check": "checker", "name": err, "kind": "timeout" if err == "timeout" else "rejected"}]
        out["error"] = err if err.startswith("crashed") else None
        return out
    det = _cases(s) + _cross(s["properties"]["lean_cross_check"])
    for c in s["unprioritised_conflicts"]["concurrent"]:
        det.append({"check": "conflict", "name": f"{c['item']}: {c['level']} ({c['rule']}) vs {c['other_level']} ({c['other_rule']})",
                    "kind": "witness"})
    out["detections"] = det
    return out


def run_one(fault: dict | None, base: Path, checkers: list[str], timeout: int, keep: bool) -> dict:
    fid = fault["id"] if fault else "baseline"
    t0 = time.perf_counter()
    ws = workspace(base)
    log(f"{fid}: start in {ws}")
    rec = {"id": fid, "results": {}}
    try:
        edited = apply(fault, ws) if fault else []
        for c in checkers:
            if fault and fault["slice"] not in SLICES[c]:
                continue
            t1 = time.perf_counter()
            log(f"{fid}: {c} start")
            r = (check_validator(ws) if c == "validator" else check_lean(ws, edited, timeout) if c == "lean"
                 else check_z3(ws, timeout) if c == "z3" else check_clingo(ws, timeout))
            r["time_s"] = round(time.perf_counter() - t1, 1)
            rec["results"][c] = r
            log(f"{fid}: {c} end: {len(r['detections'])} detections in {r['time_s']}s")
    except (ValueError, RuntimeError) as exc:
        rec["error"] = str(exc)
        log(f"{fid}: FAILED: {exc}")
    finally:
        if not keep:
            shutil.rmtree(ws, ignore_errors=True)
    rec["time_s"] = round(time.perf_counter() - t0, 1)
    log(f"{fid}: end in {rec['time_s']}s")
    return rec


# --- scoring -------------------------------------------------------------------------------------
def score(faults: list[dict], records: dict, checkers: list[str]) -> dict:
    out = {}
    for c in checkers:
        app_ = [f for f in faults if f["slice"] in SLICES[c] and c in records[f["id"]]["results"]]
        det = [f for f in app_ if records[f["id"]]["results"][c]["detections"]]
        prop = [f for f in det if any(d["check"] in ("property", "totality", "conflict") for d in records[f["id"]]["results"][c]["detections"])]
        out[c] = {"faults": len(app_), "detected": len(det), "by_property": len(prop),
                  "recall": round(len(det) / len(app_), 3) if app_ else None,
                  "missed": [f["id"] for f in app_ if f not in det]}
    return out


def _cell(r: dict | None) -> str:
    if r is None:
        return "—"
    d = r["detections"]
    if not d:
        return "not detected"
    props = sorted({x.get("property") or x["check"] for x in d if x["check"] in ("property", "totality", "conflict")})
    cases = sum(x["check"] == "case" for x in d)
    other = sorted({x["check"] for x in d if x["check"] in ("validator", "generator", "checker")})
    kinds = sorted({x["kind"] for x in d})
    parts = [", ".join(props)] if props else []
    if cases:
        parts.append(f"{cases} case entries")
    parts += other
    return "; ".join(parts) + f" ({', '.join(kinds)})"


def report(faults: list[dict], records: dict, scores: dict, checkers: list[str], baseline: dict) -> str:
    names = {"validator": "Rule validator", "lean": "Lean 4", "z3": "Z3", "clingo": "clingo"}
    L = ["# Seeded faults: results", "",
         "Generated by `python -m app.rulesolve faults --report` from `tests/seeded-faults/np/faults.toml`. Do not edit by hand.",
         "",
         "Each cell lists what caught the fault: the properties whose check failed (C1-C4, F1a-c, F2a-g, or",
         "\"data check\" for the Lean data theorems), the signed case entries answered differently, and",
         "validator or generator refusals; then the kinds of result: *witness* (a concrete input, case or",
         "atom; for Lean, `decide` evaluating the statement to false), *proof failed* (a Lean proof no longer",
         "goes through, no input given), *unknown* or *timeout*, *rejected* (the input was refused). \"Not",
         "detected\" means every check still holds: proved for all inputs (Lean, Z3) or exhaustive over the",
         "finite data (clingo). A dash: the checker does not cover the fault's slice.", "",
         "Baseline (no fault): " + ", ".join(f"{names[c]} {len(baseline['results'][c]['detections'])} detections"
                                             for c in checkers if c in baseline["results"]) + ".", "",
         "| Fault | Class | Planted | " + " | ".join(names[c] for c in checkers) + " |",
         "|---|---|---|" + "---|" * len(checkers)]
    for f in faults:
        r = records[f["id"]]
        cells = [_cell(r["results"].get(c)) if "error" not in r else "error: " + r["error"][:80] for c in checkers]
        L.append(f"| {f['id']} | {f['class']} | {', '.join(f['planted'])} | " + " | ".join(cells) + " |")
    L.append("| **Detected** | | | " + " | ".join(f"{scores[c]['detected']} of {scores[c]['faults']}" for c in checkers) + " |")
    L.append("| **By a property** | | | " + " | ".join(f"{scores[c]['by_property']} of {scores[c]['faults']}" for c in checkers) + " |")
    L += ["", "Recall per checker (faults detected / faults in the slices it covers): " +
          "; ".join(f"{names[c]} {scores[c]['detected']}/{scores[c]['faults']}" for c in checkers) + ".", "",
          "## The faults", ""]
    for f in faults:
        L.append(f"- **{f['id']}** ({f['slice']}, {f['class']}{', pilot ' + f['pilot'] if f.get('pilot') else ''}): {f['what']}")
    return "\n".join(L) + "\n"


def run(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.rulesolve faults", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--faults", type=Path, default=FAULTS)
    ap.add_argument("--only", nargs="*", help="fault ids to run (default: all)")
    ap.add_argument("--checkers", nargs="*", choices=CHECKERS, default=CHECKERS)
    ap.add_argument("--jobs", type=int, default=3, help="faults run at once (default 3)")
    ap.add_argument("--timeout", type=int, default=1800, help="seconds per checker run (default 1800)")
    ap.add_argument("--min-recall", type=float, default=0.9)
    ap.add_argument("--out", type=Path, default=OUT, help=f"JSON results (default: {OUT.relative_to(ROOT)})")
    ap.add_argument("--report", type=Path, help="write the results table (Markdown) here")
    ap.add_argument("--keep", action="store_true", help="keep the workspaces")
    ap.add_argument("--work", type=Path, help="where to make the workspaces (default: a temporary directory)")
    ap.add_argument("--log", type=Path, default=LOG)
    ap.add_argument("--lean-cases", type=Path, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.lean_cases:
        return _lean_cases(a.lean_cases)
    t0 = time.perf_counter()
    a.log.parent.mkdir(parents=True, exist_ok=True)
    z3_common.LOG_FILE = a.log
    log(f"log file: {a.log}")
    faults = load(a.faults)
    if a.only:
        unknown = set(a.only) - {f["id"] for f in faults}
        if unknown:
            print(f"unknown fault ids: {sorted(unknown)}", file=sys.stderr)
            return 2
        faults = [f for f in faults if f["id"] in a.only]
    base = Path(tempfile.mkdtemp(prefix="laws-lean-faults-", dir=a.work))
    log(f"{len(faults)} faults, checkers {a.checkers}, {a.jobs} at once, workspaces in {base}")

    baseline = run_one(None, base, a.checkers, a.timeout, a.keep)
    dirty = {c: r["detections"] for c, r in baseline["results"].items() if r["detections"]}
    if "error" in baseline or dirty:
        print(json.dumps({"baseline_not_clean": dirty, "error": baseline.get("error")}, indent=1, default=str), file=sys.stderr)
        return 2
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        recs = list(ex.map(lambda f: run_one(f, base, a.checkers, a.timeout, a.keep), faults))
    records = {r["id"]: r for r in recs}
    if not a.keep:
        shutil.rmtree(base, ignore_errors=True)
    broken = {r["id"]: r["error"] for r in recs if "error" in r}
    crashed = {(r["id"], c): x["error"] for r in recs for c, x in r["results"].items() if x.get("error")}
    scores = score(faults, records, a.checkers)
    summary = {"faults": len(faults), "checkers": a.checkers, "scores": scores, "broken_faults": broken,
               "crashed": {f"{k[0]}/{k[1]}": v for k, v in crashed.items()},
               "baseline": baseline, "records": records, "time_s": round(time.perf_counter() - t0, 1)}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(summary, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    if a.report:
        a.report.write_text(report(faults, records, scores, a.checkers, baseline), encoding="utf-8")
    print(json.dumps({"scores": scores, "broken_faults": broken, "crashed": summary["crashed"],
                      "out": str(a.out), "time_s": summary["time_s"]}, indent=1, ensure_ascii=False))
    log(f"DONE in {summary['time_s']}s: " + "; ".join(f"{c} {s['detected']}/{s['faults']}" for c, s in scores.items()))
    if broken or crashed:
        return 2
    low = [c for c in ("lean", "z3", "clingo") if c in scores and scores[c]["recall"] is not None and scores[c]["recall"] < a.min_recall]
    return 1 if low else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
