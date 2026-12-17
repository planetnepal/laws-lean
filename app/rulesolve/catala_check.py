"""The Catala twin of the fiscal rules, checked against the Lean backend.

    python -m app.rulesolve catala                      # every check; exit 1 on any difference
    python -m app.rulesolve catala --summary out.json   # ... and the JSON summary to a file
    python -m app.rulesolve catala --no-random          # signed cases only

Catala is the readable twin of the Lean encoding for F1 (IGFA revenue sharing) and F2 (Income Tax Act
Schedule 1, FY 2082/83 and FY 2083/84): each pinned Nepali clause stands beside its English gloss and
the code (decision 2026-12-16, method pilot). The sources in app/rulesolve/catala/ are the pilot's
Catala arm (F1 frozen, F2 as amended for FY 2083/84), copied unchanged; clerk builds them inside that
folder (its clerk.toml stops clerk looking upward for a project root).

The check: Lean and Catala must give the same answer
  - on every expected entry of every signed fiscal case (f1.jsonl, f2.fy2082-83.jsonl, f2.fy2083-84.jsonl),
    each under the readings the entry names; a pending reading the entry leaves open is run under every
    alternative, by both (Lean ranges over them; here every alternative is a separate Catala query and
    the answers are combined the same way: one answer if they agree, otherwise unsettled);
  - on 10,000 random incomes x 8 taxpayer statuses, both fiscal years, under the adopted readings with
    the pending F2-first-band-scope at its first alternative (Lean's `lawslean random`).
Amounts are compared as exact fractions. Each difference is named. Catala's answers are also compared
with the signed outcomes.

The Python here is plumbing, not law: it builds the JSON inputs for the Catala scopes, runs `catala
interpret`, and reads the exact results (adapted from experiments/method-pilot/catala/tools/).
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[2]
CATALA = Path(__file__).resolve().parent / "catala"
F1_SRC, F2_SRC = "f1_revenue_sharing.catala_en", "f2_income_tax.catala_en"
CASES = ROOT / "experiments/method-pilot/cases"
F1_FILE = "f1.jsonl"
F2_FILES = {"2082-83": "f2.fy2082-83.jsonl", "2083-84": "f2.fy2083-84.jsonl"}
INCOMES = CASES / "f2.random-incomes.txt"
LOG = ROOT / "app/rulesolve/.runs/catala.log"
TIMEOUT = 900
LOG_FILE: Path | None = None


def log(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} catala: {msg}"
    print(line, file=sys.stderr, flush=True)
    if LOG_FILE:
        with LOG_FILE.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")


# --- the toolchain ---------------------------------------------------------------------------------
def toolchain_env() -> dict:
    """The environment to run catala and clerk in: the opam switch `catala` when opam has it (its clerk
    finds its runtime only inside the switch), otherwise the inherited environment."""
    env = dict(os.environ)
    opam = shutil.which("opam")
    if not opam:
        return env
    try:
        p = subprocess.run([opam, "env", "--switch=catala", "--set-switch"], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return env
    if p.returncode:
        return env
    for part in p.stdout.split(";"):
        part = part.strip()
        if "=" in part and not part.startswith("export"):
            k, v = part.split("=", 1)
            env[k.strip()] = v.strip().strip("'\"")
    return env


ENV: dict | None = None


def env() -> dict:
    global ENV
    if ENV is None:
        ENV = toolchain_env()
    return ENV


def available() -> bool:
    return shutil.which("catala", path=env().get("PATH")) is not None and shutil.which("clerk", path=env().get("PATH")) is not None


def ensure_built(timeout: int = TIMEOUT) -> None:
    """Build the Catala standard library inside app/rulesolve/catala/ (clerk start), once."""
    if (CATALA / "_build/libcatala").is_dir():
        return
    log("clerk start (standard library into app/rulesolve/catala/_build)")
    p = subprocess.run(["clerk", "start"], cwd=CATALA, capture_output=True, text=True, timeout=timeout, env=env())
    if p.returncode:
        raise RuntimeError(f"clerk start failed: {(p.stderr or p.stdout)[-1500:]}")


def catala(src: str, scope: str, payload: dict, timeout: int = TIMEOUT) -> dict:
    """Run one scope on one JSON input; return the parsed JSON output, or {"_error": text}."""
    inp = CATALA / "_build" / f"input-{os.getpid()}.json"
    inp.parent.mkdir(exist_ok=True)
    inp.write_text(json.dumps(payload), encoding="utf-8")
    t0 = time.monotonic()
    try:
        p = subprocess.run(["catala", "interpret", "--color=never", "--disable-warnings", src, "-s", scope, "-F", "json",
                            f"--input={inp}"], cwd=CATALA, capture_output=True, text=True, timeout=timeout, env=env())
    finally:
        inp.unlink(missing_ok=True)
    log(f"catala {scope} ({src}, {len(payload.get('queries', [1]))} queries): exit {p.returncode} in {time.monotonic() - t0:.1f}s")
    if p.returncode:
        return {"_error": (p.stderr or p.stdout).strip()}
    return json.loads(p.stdout)


# --- comparing answers -----------------------------------------------------------------------------
def frac(s) -> Fraction:
    return Fraction(str(s))


def fmt(q) -> int | str:
    q = Fraction(q)
    return q.numerator if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def same(a, b) -> bool:
    """Two outcomes agree: same keys, amounts equal as exact fractions; an `unsettled` explanation
    in words may differ (both say the text settles nothing)."""
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return False
        return all((k == "unsettled" and isinstance(a[k], str) and isinstance(b[k], str)) or same(a[k], b[k]) for k in a)
    if isinstance(a, (dict, list)) or isinstance(b, (dict, list)):
        return a == b
    try:
        return frac(a) == frac(b)
    except (ValueError, ZeroDivisionError):
        return a == b


# --- F1: revenue sharing ---------------------------------------------------------------------------
F1_ROUNDING = {"D-act-silent": "ActSilent", "largest-remainder": "LargestRemainder", "holder-keeps": "HolderKeeps",
               "truncate-to-federation": "TruncateToFederation"}
F1_DCC = {"not-recipient": "NotRecipient", "co-recipient": "CoRecipient"}
F1_FREE = {"F1-round": ["largest-remainder", "holder-keeps"], "F1-dcc": ["not-recipient", "co-recipient"]}
F1_MODELLED = set(F1_FREE)
F1_HEADS = {  # the revenue heads each provision of the cases stands for
    "s5.2": [("HouseLandRegistrationFee", "Municipality"), ("EntertainmentTax", "Municipality"), ("AdvertisementTax", "Municipality")],
    "s6.2": [("ValueAddedTax", "GovernmentOfNepal"), ("ExciseOnDomesticProduction", "GovernmentOfNepal")],
    "s6a.2": [("VehicleTax", "ProvincialGovernment")],
    "s7.2": [({"Royalty": h}, "GovernmentOfNepal") for h in ["Mountaineering", "Electricity", "Forest", "MinesAndMinerals", "WaterAndOtherResources"]],
    "s5.1.a.proviso1": [("VehicleTax", "Municipality")],
}
F1_TIER = {"Federation": "federation", "ProvinceTier": "province", "LocalTier": "local", "DistrictCoordinationCommittee": "DCC"}
F1_OPEN = {"NoAffectedUnitInColumn": "The Act does not say who takes a royalty column when no unit in it is affected.",
           "RoundingLeftOpenByTheAct": "The Act states percentages only; any allocation in the admissible class is lawful.",
           "ReadingInapplicable": "truncate-to-federation has no meaning where the federation takes no part."}


def f1_queries(inp: dict, r: dict) -> tuple[list[dict], dict]:
    prov, names = inp["provision"], {}
    if prov == "s7.2" and "affected_provinces" not in inp:     # a column-total case: one unit per column
        aps, als = [{"id": 1, "weight": 1}], [{"id": 1, "weight": 1}]
        names = {("AffectedProvince", "1"): "province", ("AffectedLocal", "1"): "local"}
    else:
        aps, als = [], []
        for i, (n, w) in enumerate(inp.get("affected_provinces", {}).items(), 1):
            aps.append({"id": i, "weight": w})
            names[("AffectedProvince", str(i))] = n
        for i, (n, w) in enumerate(inp.get("affected_locals", {}).items(), 1):
            als.append({"id": i, "weight": w})
            names[("AffectedLocal", str(i))] = n
    rd = {"rounding": F1_ROUNDING[r.get("F1-round", "largest-remainder")], "dcc": F1_DCC[r.get("F1-dcc", "not-recipient")]}
    return [{"revenue": rev, "collector": coll, "pool": inp["pool"], "affected_provinces": aps, "affected_locals": als,
             "dcc_weight": inp.get("dcc_weight", 0), "readings": rd} for rev, coll in F1_HEADS[prov]], names


def f1_outcome(answer: dict, names: dict, provision: str) -> dict:
    if "Open" in answer:
        o = answer["Open"]
        return {"unsettled": F1_OPEN[o if isinstance(o, str) else next(iter(o))]}
    shares: dict = {}
    for s in answer["Allocation"]:
        r = s["recipient"]
        if isinstance(r, str):
            name = F1_TIER[r]
        else:
            (k, v), = r.items()
            name = names[(k, str(v))]
        shares[name] = shares.get(name, 0) + int(s["amount"])
    if provision in ("s5.2", "s6a.2", "s5.1.a.proviso1"):
        shares.setdefault("province", 0)
        shares.setdefault("local", 0)
    return {"shares": shares}


# --- F2: income tax --------------------------------------------------------------------------------
F2_PENDING = {"F2-first-band-scope": ["all-income", "employment-only", "literal-cliff"]}
F2_SIGNED = {"F2-surcharge": "pct-of-rate", "F2-surcharge-base": "slice-wise"}
F2_ENUM = {"F2-first-band-scope": ("first_band_scope", {"all-income": "AllIncome", "employment-only": "EmploymentOnly", "literal-cliff": "LiteralCliff"}),
           "F2-surcharge": ("surcharge", {"pct-of-rate": "PctOfRate", "percentage-points": "PercentagePoints"}),
           "F2-surcharge-base": ("surcharge_base", {"slice-wise": "SliceWise", "whole-d-band": "WholeDBand", "tiers-exclusive": "TiersExclusive"})}
F2_MODELLED = set(F2_ENUM)
F2_YEAR = {"2082-83": "FY2082_83", "2083-84": "FY2083_84"}


def _person(woman: bool = False, exempt: bool = False) -> dict:
    return {"is_resident": True, "is_woman": woman, "registered_sole_proprietorship_firm": False,
            "income_is_pension": False, "contributes_to_pension_fund_or_ssf": exempt}


def f2_query(inp: dict, readings: dict, year: str) -> dict:
    full = {k: v[0] for k, v in F2_PENDING.items()} | F2_SIGNED | readings
    fbe, status = inp["first_band_exempt"], inp["status"]
    return {"fiscal_year": F2_YEAR[year], "schedule": "Couple" if inp["schedule"] == "couple" else "Individual",
            "taxable_income": inp["taxable_income"], "employment_income": inp["employment_income"],
            "other_income": inp["other_income"],
            "taxpayer": _person(woman=status.startswith("woman-"), exempt=fbe in ("all", "one spouse")),
            "spouse": _person(exempt=fbe == "all"),
            "readings": {F2_ENUM[k][0]: F2_ENUM[k][1][v] for k, v in full.items()}}


def f2_status_input(status: str, y: int) -> dict:
    """The input the signed cases use for a status at income y (the pilot brief)."""
    emp, oth = y, 0
    if status == "individual-other":
        emp, oth = 0, y
    elif status == "woman-mixed":
        oth = min(y, 10_000_000)
        emp = y - oth
    fbe = {"individual-exempt": "all", "couple-exempt": "all", "couple-one-exempt": "one spouse"}.get(status, "none")
    return {"status": status, "schedule": "couple" if status.startswith("couple-") else "individual",
            "taxable_income": y, "employment_income": emp, "other_income": oth, "first_band_exempt": fbe}


def f2_range(ans: dict) -> tuple[Fraction, Fraction]:
    if "Settled" in ans:
        v = frac(ans["Settled"])
        return v, v
    return frac(ans["Unsettled"]["low"]), frac(ans["Unsettled"]["high"])


def f2_outcome(ranges: list[tuple[Fraction, Fraction]]) -> dict:
    lo, hi = min(r[0] for r in ranges), max(r[1] for r in ranges)
    return {"tax": fmt(lo)} if lo == hi else {"unsettled": {"min": fmt(lo), "max": fmt(hi)}}


# --- answering the signed cases --------------------------------------------------------------------
def completions(readings: dict, free: dict) -> list[dict]:
    keys = [k for k in free if k not in readings]
    return [readings | dict(zip(keys, combo)) for combo in itertools.product(*(free[k] for k in keys))]


def load(file: str) -> list[dict]:
    return [json.loads(l) for l in (CASES / file).read_text(encoding="utf-8").splitlines() if l.strip()]


def answer_f1(cases: list[dict]) -> list[dict]:
    jobs = []
    for c in cases:
        for e in c["expected"]:
            for r in completions(e["readings"], F1_FREE):
                qs, names = f1_queries(c["input"], r)
                jobs += [(c, e, q, names) for q in qs]
    res = catala(F1_SRC, "Batch", {"queries": [j[2] for j in jobs]})
    if "_error" in res:
        raise RuntimeError(f"Catala F1 batch failed: {res['_error'][-1500:]}")
    grouped: dict = {}
    for (c, e, q, names), r1 in zip(jobs, res["results"]):
        key = (c["id"], json.dumps(e["readings"], sort_keys=True))
        grouped.setdefault(key, (c, e, []))[2].append(f1_outcome(r1["answer"], names, c["input"]["provision"]))
    out = []
    for c, e, outs in grouped.values():
        first = outs[0]
        o = first if all(same(x, first) for x in outs) else {"unsettled": "answers differ across pending alternatives"}
        out.append({"file": F1_FILE, "case": c, "entry": e, "outcome": o})
    return out


def answer_f2(cases: list[dict], year: str) -> list[dict]:
    jobs = []
    for c in cases:
        for e in c["expected"]:
            for r in completions(e["readings"], F2_PENDING):
                jobs.append((c, e, f2_query(c["input"], r, year)))
    res = catala(F2_SRC, "Batch", {"queries": [j[2] for j in jobs]})
    if "_error" in res:
        raise RuntimeError(f"Catala F2 batch failed (FY {year}): {res['_error'][-1500:]}")
    grouped: dict = {}
    for (c, e, _), a in zip(jobs, res["answers"]):
        key = (c["id"], json.dumps(e["readings"], sort_keys=True))
        grouped.setdefault(key, (c, e, []))[2].append(f2_range(a))
    return [{"file": F2_FILES[year], "case": c, "entry": e, "outcome": f2_outcome(rs)} for c, e, rs in grouped.values()]


def unmodelled(entry: dict, modelled: set) -> list[str]:
    return sorted(k for k in entry["readings"] if k not in modelled)


def check_cases(no_build: bool) -> dict:
    from app.rulesolve import lean_backend as lean
    jobs = [(F1_FILE, load(F1_FILE), F1_MODELLED)] + [(f, load(f), F2_MODELLED) for f in F2_FILES.values()]
    cat = []
    for f, cases, modelled in jobs:
        bad = [(c["id"], k) for c in cases for e in c["expected"] for k in unmodelled(e, modelled)]
        if bad:
            raise ValueError(f"{f}: readings the Catala encoding does not model: {bad[:5]}")
        cat += answer_f1(cases) if f == F1_FILE else answer_f2(cases, next(y for y, n in F2_FILES.items() if n == f))
    if not no_build:
        lean.build()
    la = lean.answer(cases=[(x["file"], x["case"]) for x in cat if x["entry"] is x["case"]["expected"][0]])
    lean_by = {(a.case["id"], json.dumps(a.entry["readings"], sort_keys=True)): a.outcome for a in la}
    diffs, wrong = [], []
    for x in cat:
        key = (x["case"]["id"], json.dumps(x["entry"]["readings"], sort_keys=True))
        lo = lean_by.get(key)
        if lo is None or not same(lo, x["outcome"]):
            diffs.append({"id": key[0], "readings": x["entry"]["readings"], "lean": lo, "catala": x["outcome"]})
        if not same(x["entry"]["outcome"], x["outcome"]):
            wrong.append({"id": key[0], "readings": x["entry"]["readings"], "expected": x["entry"]["outcome"], "catala": x["outcome"]})
    by_file = {}
    for x in cat:
        by_file[x["file"]] = by_file.get(x["file"], 0) + 1
    log(f"signed cases: {len(cat)} entries ({by_file}); Lean and Catala differ on {len(diffs)}; Catala differs from the signed outcome on {len(wrong)}")
    return {"compared": len(cat), "by_file": by_file, "differ": diffs, "catala_wrong": wrong}


# --- the random incomes ----------------------------------------------------------------------------
STATUSES = ["individual-employment", "individual-other", "individual-exempt", "woman-remuneration", "woman-mixed",
            "couple-employment", "couple-exempt", "couple-one-exempt"]


def cell(v: str) -> tuple[Fraction, Fraction]:
    v = v.strip().strip('"')
    if v.startswith("unsettled:"):
        lo, hi = v.removeprefix("unsettled:").split("..")
        return frac(lo), frac(hi)
    return frac(v), frac(v)


def catala_random(year: str, incomes: list[int]) -> dict:
    rows = {}
    for st in STATUSES:
        res = catala(F2_SRC, "Batch", {"queries": [f2_query(f2_status_input(st, y), {}, year) for y in incomes]})
        if "_error" in res:
            raise RuntimeError(f"Catala random batch failed ({st}, FY {year}): {res['_error'][-1500:]}")
        for y, a in zip(incomes, res["answers"]):
            rows[(y, st)] = f2_range(a)
    return rows


def lean_random(year: str, timeout: int = TIMEOUT) -> dict:
    from app.rulesolve.lean_backend import EXE
    args = [str(EXE), "random", str(INCOMES)] + (["2083-84"] if year == "2083-84" else [])
    p = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"lawslean random failed: {p.stderr[-1500:]}")
    rows = {}
    for line in p.stdout.splitlines():
        y, st, v = line.split("\t")
        rows[(int(y), st)] = cell(v)
    return rows


def check_random() -> dict:
    incomes = [int(x) for x in INCOMES.read_text(encoding="utf-8").split()]
    out = {"incomes": len(incomes), "statuses": len(STATUSES), "years": {}}
    for year in F2_FILES:
        t0 = time.monotonic()
        L, C = lean_random(year), catala_random(year, incomes)
        keys = sorted(set(L) | set(C))
        diffs = [{"income": y, "status": st, "lean": [fmt(x) for x in L[(y, st)]] if (y, st) in L else None,
                  "catala": [fmt(x) for x in C[(y, st)]] if (y, st) in C else None}
                 for y, st in keys if L.get((y, st)) != C.get((y, st))]
        out["years"][year] = {"compared": len(keys), "differ": diffs}
        log(f"random FY {year}: {len(keys)} answers compared, {len(diffs)} differ ({time.monotonic() - t0:.1f}s)")
    return out


def run(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.rulesolve catala", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--summary", type=Path, help="write the JSON summary here as well as to stdout")
    ap.add_argument("--no-build", action="store_true", help="use the Lean executable as last built")
    ap.add_argument("--no-random", action="store_true", help="skip the random incomes")
    ap.add_argument("--log", type=Path, default=LOG, help=f"timestamped log file (default: {LOG.relative_to(ROOT)})")
    a = ap.parse_args(argv)
    t0 = time.monotonic()
    a.log.parent.mkdir(parents=True, exist_ok=True)
    global LOG_FILE
    LOG_FILE = a.log
    log(f"log file: {a.log}")
    if not available():
        print("catala and clerk not found (opam switch `catala`, or on PATH)", file=sys.stderr)
        return 2
    try:
        ensure_built()
        cases = check_cases(a.no_build)
        rnd = None if a.no_random else check_random()
    except (ValueError, KeyError) as exc:
        print(f"bad case: {exc}", file=sys.stderr)
        return 2
    differ = len(cases["differ"]) + (sum(len(y["differ"]) for y in rnd["years"].values()) if rnd else 0)
    summary = {"sources": [f"app/rulesolve/catala/{F1_SRC}", f"app/rulesolve/catala/{F2_SRC}"],
               "cases": cases, "random": rnd, "differences": differ, "time_s": round(time.monotonic() - t0, 1)}
    text = json.dumps(summary, indent=1, ensure_ascii=False)
    if a.summary:
        a.summary.write_text(text + "\n", encoding="utf-8")
    print(text)
    log(f"done in {summary['time_s']}s: {differ} differences between Lean and Catala; "
        f"Catala differs from {len(cases['catala_wrong'])} signed outcomes")
    return 0 if differ == 0 and not cases["catala_wrong"] else 1
