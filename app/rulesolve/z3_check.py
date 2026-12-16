"""`python -m app.rulesolve z3`: the Z3 checker for the fiscal slices (F1, F2).

    python -m app.rulesolve z3                          # totality, every signed fiscal case, agreement with Lean
    python -m app.rulesolve z3 --summary out.json       # ... and the JSON summary to a file
    python -m app.rulesolve z3 --rules DIR --no-lean    # check other .rule files (laid out like data/rules/np)

Three checks (design: docs/decisions/2026-12-16-method-pilot-decision.md, Z3 checks F1 and F2):
1. totality, for every fiscal provision: every input has an answer and only one. F2: every fiscal
   year, status table and first-band exemption, under the adopted readings and under each alternative
   reading one at a time; the income, its split, sex, residence and the gap choices are free. F1: every
   sharing provision under both rounding conventions for every pool; the royalty division among
   affected units for every unit configuration in the signed cases. A failing check names an input.
2. cases: every signed fiscal entry (or the given cases) answered by Z3 and compared with `expected`.
3. agreement: the same entries answered by the Lean backend; Z3 and Lean must give the same outcome.
4. properties (z3_props.py): the pilot's fiscal properties on these models; for every F1 and F2
   theorem of the Lean backend, the Z3 queries that state the same thing must reach the same verdict
   (proved, or refuted, with Lean's counterexample values); every Z3 counterexample, answered as a
   case by Z3 and by Lean, must get the same answer.
Exit code: 0 when everything holds, 1 when a check fails, 2 on bad input.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

import z3

from app.rulesolve import z3_common, z3_f1, z3_f2, z3_props
from app.rulesolve.lean_gen import ROOT
from app.rulesolve.z3_common import TrackedSolver, log, totality

RULES = ROOT / "data/rules/np"
LOG = ROOT / "app/rulesolve/.runs/z3.log"
FISCAL_FILES = ["f1.jsonl", "f2.fy2082-83.jsonl", "f2.fy2083-84.jsonl"]
EXEMPT = {"individual": ["none", "all"], "couple": ["none", "all", "one spouse"]}


def _reading_sets(alternatives: dict, defaults: dict, disputes: list[str]) -> list[dict]:
    """The adopted readings, then each alternative of each dispute with the others adopted."""
    out = [{}]
    for d in disputes:
        out += [{d: alt} for alt in alternatives[d] if alt != defaults[d]]
    return out


def f2_totality(T: dict) -> list[dict]:
    recs = []
    for fy, tables in sorted(T.items()):
        two_tier = tables["individual"]["G"] is not None
        disputes = ["F2-first-band-scope", "F2-womens-rebate"] + (["F2-surcharge", "F2-surcharge-base"] if two_tier else [])
        for rd in _reading_sets(z3_f2.ALTERNATIVES, z3_f2.DEFAULT_READINGS, disputes):
            for schedule, kinds in EXEMPT.items():
                for ek in kinds:
                    ts, tp = TrackedSolver(), z3_f2.Taxpayer("t")
                    z3_f2.encode(ts, tp, tables[schedule], schedule, ek, rd, fy)
                    res = totality(ts, tp.outputs, [tp.final], tp.inputs)
                    recs.append({"slice": "F2", "fy": fy, "provision": tables[schedule]["clause"], "schedule": schedule,
                                 "first_band_exempt": ek, "readings": rd, **res})
                    log(f"F2 {fy} {schedule} {ek} {rd or 'adopted'}: total={res['total']} unique={res['unique']} "
                        f"{res['time_s']}s")
    return recs


def f1_totality(T: dict, cases: list[dict]) -> list[dict]:
    recs = []
    provisions = [p for p in T if p != "s7.2"] + ["s5.1.a.proviso1"]
    units = {json.dumps({k: c["input"][k] for k in ("affected_provinces", "affected_locals", "dcc_weight") if k in c["input"]},
                        sort_keys=True) for c in cases if c["input"].get("provision") == "s7.2"}
    # each column empty in turn, whether or not a signed case has that shape
    units |= {json.dumps({"affected_provinces": {}, "affected_locals": {"L1": 1}}, sort_keys=True),
              json.dumps({"affected_provinces": {"P1": 1}, "affected_locals": {}}, sort_keys=True)}
    jobs = [({"provision": p}, {}) for p in provisions] + [({"provision": "s7.2", **json.loads(u)}, {}) for u in sorted(units)]
    jobs += [({"provision": "s7.2", **json.loads(u)}, {"F1-dcc": "co-recipient"}) for u in sorted(units) if '"dcc_weight"' in u]
    jobs += [({"provision": "s5.1.a.proviso1"}, {"F1-vehicle-proviso": "shared-via-s6a"})]
    for inp, rd in jobs:
        for rnd in z3_f1.ROUNDINGS:
            readings = {**rd, "F1-round": rnd}
            ts = TrackedSolver()
            pool = z3.Int("pool")
            out, helpers = z3_f1.encode(ts, inp, readings, T, pool)
            res = totality(ts, list(out.values()) + helpers, list(out.values()), [pool])
            rec = {"slice": "F1", "provision": inp["provision"], "input": inp, "readings": readings, **res}
            if ("affected_provinces" in inp or "affected_locals" in inp) and (not inp.get("affected_provinces") or not (
                    inp.get("affected_locals") or (rd.get("F1-dcc") == "co-recipient" and inp.get("dcc_weight")))):
                # a column with no affected unit: the Act names no recipient (signed as unsettled)
                rec["known_gap"] = "no recipient for an empty column; the signed cases answer unsettled"
            recs.append(rec)
            log(f"F1 {json.dumps(inp)} {readings}: total={res['total']} unique={res['unique']} {res['time_s']}s")
    return recs


def z3_answers(cases: list[tuple[str | None, dict]], T1: dict, T2: dict) -> list[dict]:
    out = []
    for f, case in cases:
        entries = case.get("expected") or [{"readings": r} for r in case.get("readings", [{}])]
        for e in entries:
            if "provision" in case["input"]:
                o, note = z3_f1.outcome(case["input"], e["readings"], T1)
            elif "schedule" in case["input"]:
                o, note = z3_f2.outcome(case, e["readings"], T2)
            else:
                raise ValueError(f"{case.get('id')}: not a fiscal case (no provision or schedule)")
            rec = {"id": case["id"], "readings": e["readings"], "outcome": o, "note": note}
            if "outcome" in e:
                rec["correct"] = _same(e["outcome"], o)
                rec["expected"] = e["outcome"]
            out.append(rec)
    return out


def _same(a: dict, b: dict) -> bool:
    if set(a) == {"unsettled"} == set(b) and isinstance(a["unsettled"], str) and isinstance(b["unsettled"], str):
        return True              # both say the text settles nothing; the explanation may differ
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def run(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.rulesolve z3", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rules", type=Path, default=RULES, help="rules directory with f1/ and f2/ (default: data/rules/np)")
    ap.add_argument("--cases", type=Path, nargs="*", help="JSON-lines fiscal case files (default: every signed fiscal case)")
    ap.add_argument("--answers", type=Path, help="write Z3's answers here as JSON lines")
    ap.add_argument("--summary", type=Path, help="write the JSON summary here as well as to stdout")
    ap.add_argument("--no-lean", action="store_true", help="skip the agreement check with the Lean backend")
    ap.add_argument("--no-build", action="store_true", help="use the Lean executable as last built")
    ap.add_argument("--no-totality", action="store_true", help="skip the totality check")
    ap.add_argument("--no-properties", action="store_true", help="skip the properties and their cross-check with Lean")
    ap.add_argument("--properties-out", type=Path, help="write every property query's record here (JSON)")
    ap.add_argument("--log", type=Path, default=LOG, help=f"timestamped log file (default: {LOG.relative_to(ROOT)})")
    a = ap.parse_args(argv)
    t0 = time.perf_counter()
    a.log.parent.mkdir(parents=True, exist_ok=True)
    z3_common.LOG_FILE = a.log
    log(f"log file: {a.log}")

    from app.rulesolve import lean_backend as lean
    T1 = z3_f1.tables(a.rules / "f1") if (a.rules / "f1").is_dir() else None
    T2 = z3_f2.tables(a.rules / "f2") if (a.rules / "f2").is_dir() else None
    try:
        cases = lean.load_cases(FISCAL_FILES) if not a.cases else [
            (None, json.loads(line)) for p in a.cases for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
        if T1 is None:
            cases = [c for c in cases if "provision" not in c[1]["input"]]
        # a rules directory without a slice or fiscal year: its cases are left out
        cases = [c for c in cases if "schedule" not in c[1]["input"] or (T2 and z3_f2.fiscal_year(c[1]) in T2)]
        log(f"answering {sum(len(c.get('expected') or c.get('readings', [{}])) for _, c in cases)} entries")
        answers = z3_answers(cases, T1, T2)
    except (ValueError, KeyError) as exc:
        print(f"bad case: {exc}", file=sys.stderr)
        return 2

    total = []
    if not a.no_totality:
        if T2 is not None:
            total += f2_totality(T2)
        if T1 is not None:
            total += f1_totality(T1, [c for _, c in lean.load_cases(["f1.jsonl"])])

    disagree, lean_compared = [], 0
    if not a.no_lean:
        if not a.no_build:
            lean.build()
        for x, z in zip(lean.answer(cases=cases), answers):
            assert x.case["id"] == z["id"] and x.entry["readings"] == z["readings"]
            lean_compared += 1
            if not _same(x.outcome, z["outcome"]):
                disagree.append({"id": z["id"], "readings": z["readings"], "lean": x.outcome, "z3": z["outcome"]})

    props = None
    if not a.no_properties and T1 is not None and T2 is not None:
        P = z3_props.Props(T1, T2)
        records = P.sweep()
        cc = z3_props.cross_check(P, lean.theorems()) if a.rules.resolve() == RULES.resolve() else None
        rp = z3_props.replay(P, None if a.no_lean else (lambda cs: lean.answer(cases=cs)))
        unknown = [r["key"] for r in P.records.values() if r.get("result") == "unknown"]
        props = {"queries": len(P.records), "by_property": z3_props.summary(list(P.records.values())),
                 "unknown": unknown, "lean_cross_check": cc, "counterexamples": rp}
        log(f"properties: {len(P.records)} queries; cross-check "
            + (f"{cc['agree']}/{cc['checks']} agree over {cc['claims']} Lean theorems" if cc else "skipped (other rules)")
            + f"; counterexample inputs {rp['inputs']}, answered by Lean {rp['lean_compared']}, differ {len(rp['differ'])}")
        if a.properties_out:
            a.properties_out.write_text(json.dumps(list(P.records.values()), indent=1, default=str) + "\n", encoding="utf-8")

    if a.answers:
        with a.answers.open("w", encoding="utf-8") as fh:
            for z in answers:
                fh.write(json.dumps({k: v for k, v in z.items() if k != "expected"}, ensure_ascii=False) + "\n")
    wrong = [{"id": z["id"], "readings": z["readings"], "expected": z["expected"], "got": z["outcome"]}
             for z in answers if z.get("correct") is False]
    failing = [r for r in total if (r["total"] is not True or r["unique"] is not True)
               and not (r.get("known_gap") and r["total"] is False and r["unique"] is True)]
    summary = {
        "rules": str(a.rules.resolve().relative_to(ROOT)) if a.rules.resolve().is_relative_to(ROOT) else str(a.rules),
        "totality": {"checked": len(total), "failing": failing,
                     "known_gaps": [r for r in total if r.get("known_gap")],
                     "by_provision": _by_provision(total)},
        "cases": {"answered": len(answers), "compared": sum("correct" in z for z in answers),
                  "correct": sum(z.get("correct") is True for z in answers), "wrong": wrong},
        "lean": None if a.no_lean else {"compared": lean_compared, "disagree": disagree},
        "properties": props,
        "time_s": round(time.perf_counter() - t0, 1),
    }
    text = json.dumps(summary, indent=1, ensure_ascii=False)
    if a.summary:
        a.summary.write_text(text + "\n", encoding="utf-8")
    print(text)
    log(f"done in {summary['time_s']}s: totality {len(total) - len(failing)}/{len(total)}, cases "
        f"{summary['cases']['correct']}/{summary['cases']['compared']}, lean disagreements {len(disagree)}")
    props_bad = props is not None and bool(
        props["unknown"] or props["counterexamples"]["differ"]
        or (props["lean_cross_check"] and (props["lean_cross_check"]["disagree"] or props["lean_cross_check"]["no_claim"]
                                           or props["lean_cross_check"]["no_theorem"])))
    return 0 if not failing and not wrong and not disagree and not props_bad else 1


def _by_provision(recs: list[dict]) -> dict:
    out = {}
    for r in recs:
        k = f"{r['slice']} {r.get('fy', '')} {r['provision']}".replace("  ", " ")
        o = out.setdefault(k, {"checked": 0, "total": 0, "unique": 0})
        o["checked"] += 1
        o["total"] += r["total"] is True
        o["unique"] += r["unique"] is True
    return out
