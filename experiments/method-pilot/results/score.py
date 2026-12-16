"""Score the method-pilot arms (protocol section 8) and write results/comparison.md and scores.json.

    python3 score.py

Everything measurable is recomputed here from the arms' own output files and the signed cases:
fidelity, agreement between arms on the random incomes, fault detection, size and time. The
property results are transcribed from each arm's results/properties.toml (PROPERTIES below names
the file each row comes from); the arms used different file layouts, so they are not parsed.
"""
import datetime as dt
import json
import re
import sys
import tomllib
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
CASES = PILOT / "cases"
ARMS = ["lean", "z3", "z3-c2", "clingo", "catala"]
NAMES = {"lean": "Lean 4", "z3": "Z3", "z3-c2": "Z3, second encoder (C)", "clingo": "clingo", "catala": "Catala"}
SLICES = {"lean": "CF", "z3": "CF", "z3-c2": "C", "clingo": "CF", "catala": "F"}
AMENDED = ["lean", "z3", "clingo", "catala"]


def log(msg):
    print(f"{dt.datetime.now(dt.UTC):%FT%TZ} {msg}", file=sys.stderr)


def jl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]


# ------------------------------------------------------------------ fidelity
def expected(files):
    exp = {}
    for f in files:
        for r in jl(CASES / f):
            for e in r["expected"]:
                exp[(r["id"], json.dumps(e["readings"], sort_keys=True))] = e["outcome"]
    return exp


def fidelity(exp, answers_file):
    got = {(a["id"], json.dumps(a["readings"], sort_keys=True)): a["outcome"] for a in jl(answers_file)}
    n = {"entries": len(exp), "correct": 0, "correct_unsettled": 0, "wording_only": 0,
         "incorrect": 0, "unsupported": 0, "missing": 0, "incorrect_ids": []}
    for k, want in exp.items():
        have = got.get(k)
        if have is None:
            n["missing"] += 1
        elif have == want:
            n["correct"] += 1
            n["correct_unsettled"] += "unsettled" in want
        elif "unsupported" in have:
            n["unsupported"] += 1
        elif set(want) == {"unsettled"} == set(have) and isinstance(want["unsettled"], str):
            n["correct"] += 1
            n["correct_unsettled"] += 1
            n["wording_only"] += 1          # both say the text settles nothing; only the explanation differs
        else:
            n["incorrect"] += 1
            n["incorrect_ids"].append(k[0])
    return n


C_FILES = ["c-matters.jsonl", "c-functions.jsonl", "c-laws.jsonl"]
F_FILES = ["f1.jsonl", "f2.fy2082-83.jsonl"]


def phase1_answers(arm):
    files = (C_FILES if "C" in SLICES[arm] else []) + (F_FILES if "F" in SLICES[arm] else [])
    return fidelity(expected(files), PILOT / arm / "results/answers.jsonl")


def amendment_answers(arm):
    d = PILOT / arm / "amend-fy2083-84/results"
    return {"fy2083-84": fidelity(expected(["f2.fy2083-84.jsonl"]), d / "answers.jsonl"),
            "fy2082-83 rerun": fidelity(expected(["f2.fy2082-83.jsonl"]), d / "answers-fy2082-83.jsonl")}


# ------------------------------------------------------------------ random incomes
def random_table(p):
    out = {}
    for line in Path(p).read_text(encoding="utf-8").splitlines():
        y, status, tax = line.split("\t")[:3]
        m = re.match(r"unsettled[\[:]\s*([^,\]]+?)\s*(?:,|\.\.)\s*([^\]]+?)\s*\]?$", tax)
        out[(y, status)] = ("range", m.group(1), m.group(2)) if m else ("tax", tax.strip())
    return out


def random_agreement(paths):
    tabs = {a: random_table(p) for a, p in paths.items()}
    pairs = {}
    for a, b in combinations(tabs, 2):
        keys = set(tabs[a]) | set(tabs[b])
        pairs[f"{a} vs {b}"] = {"rows": len(keys), "differ": sum(tabs[a].get(k) != tabs[b].get(k) for k in keys)}
    return pairs


# ------------------------------------------------------------------ seeded faults
PROP = re.compile(r"\b(C[1-4]|F[12][a-gA-G]|premise|well-defined)\b", re.I)


def props_named(items):
    """Property IDs named in an arm's free-form 'by property' field, normalised (F1A -> F1a)."""
    found = []
    for x in items:
        for m in PROP.findall(str(x)):
            m = m[:2] + m[2:].lower() if m[0] in "Ff" else (m if m[0] == "C" else m.lower() + " check")
            if m not in found:
                found.append(m)
    return found


def faults(arm):
    raw = tomllib.loads((PILOT / arm / "results/faults.toml").read_text(encoding="utf-8"))
    ids = set(planted())
    out = {}
    if arm in ("clingo", "lean"):
        for fid, f in raw.items():
            if fid in ids:
                bp = f.get("detected_by_property", f.get("by_property", []))
                bp = [] if str(bp).startswith("none") else (bp if isinstance(bp, list) else [bp])
                out[fid] = (f["detected"], props_named(bp))
    else:
        for f in raw.get("fault", []):
            fid = f["id"].strip('"')
            if fid in ids:
                out[fid] = (f["detected"], props_named(f.get("by_properties", [])))
    return out


def planted():
    return {f["id"]: f for f in tomllib.loads((CASES / "faults.toml").read_text(encoding="utf-8"))["fault"]}


# ------------------------------------------------------------------ size and time
STAMP = re.compile(r"20\d\d-\d\d-\d\dT\d\d:\d\d:\d\dZ")

# Which source files hold the law, which the property checks, which are generated, which are glue.
# Paths are relative to the arm folder; the FY 2082/83 encoding only (not faults/ or amend-fy2083-84/).
PARTS = {
    "lean": {"law": ["LawsLean/Default.lean", "LawsLean/C/Base.lean", "LawsLean/C/Model.lean",
                     "LawsLean/F1/Model.lean", "LawsLean/F2/Model.lean"],
             "properties": ["LawsLean/C/Props.lean", "LawsLean/F1/Props.lean", "LawsLean/F2/Props.lean"],
             "generated": ["LawsLean/C/Data.lean", "Axioms.lean"],
             "glue": ["LawsLean.lean", "Main.lean", "gen/*.py"]},
    "z3": {"law": ["src/c_model.py", "src/c_queries.py", "src/f1_model.py", "src/f2_model.py", "src/common.py"],
           "properties": ["src/run_properties.py"], "generated": [],
           "glue": ["src/run_cases.py", "src/run_random.py", "src/replay.py", "src/f1_cases.py", "src/f2_cases.py"]},
    "z3-c2": {"law": ["src/cmodel.py", "src/queries.py", "src/data.py"], "properties": ["src/props.py"],
              "generated": [], "glue": ["src/answer.py", "src/report.py"]},
    "clingo": {"law": ["enc/c.lp", "enc/f1.lp", "enc/f2.lp", "enc/readings_default.lp", "facts/c_laws.lp"],
               "properties": ["enc/props_*.lp", "tools/props_*.py", "tools/write_props.py"],
               "generated": ["facts/c_ontology.lp", "facts/c_lgoa.lp"],
               "glue": ["tools/asp.py", "tools/compare.py", "tools/gen_c_facts.py", "tools/log.py", "tools/merge.py",
                        "tools/run_c.py", "tools/run_f1.py", "tools/run_f2.py"]},
    "catala": {"law": ["*.catala_en"], "properties": ["tools/check_properties.py"], "generated": [],
               "glue": ["tools/[!c]*.py", "tools/catala_run.py", "tools/count_lines.py"]},
}


def code_lines(path: Path):
    """Non-blank, non-comment lines. In Catala, only lines inside ```catala code blocks."""
    text = path.read_text(encoding="utf-8").splitlines()
    n, block, in_code = 0, False, path.suffix != ".catala_en"
    for line in text:
        s = line.strip()
        if path.suffix == ".catala_en" and s.startswith("```"):
            in_code = s.startswith("```catala") and not in_code
            continue
        if not in_code or not s:
            continue
        if path.suffix == ".lean":
            if block:
                block = "-/" not in s
                continue
            if s.startswith("/-"):
                block = "-/" not in s
                continue
            if s.startswith("--"):
                continue
        elif path.suffix == ".lp" and s.startswith("%"):
            continue
        elif path.suffix in (".py", ".catala_en") and s.startswith("#"):
            continue
        n += 1
    return n


def size(arm):
    out = {}
    for part, globs in PARTS[arm].items():
        files = sorted({p for g in globs for p in (PILOT / arm).glob(g) if p.is_file()})
        out[part] = sum(code_lines(p) for p in files)
    return out


def phase1_hours(arm):
    start = STAMP.search((PILOT / arm / "EFFORT.md").read_text(encoding="utf-8"))[0]
    frozen = STAMP.search((PILOT / arm / "FROZEN").read_text(encoding="utf-8"))[0]
    t = lambda s: dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
    return {"start": start, "frozen": frozen, "hours_to_freeze": round((t(frozen) - t(start)).seconds / 3600, 2)}


def amendment_cost(arm):
    a = tomllib.loads((PILOT / arm / "amend-fy2083-84/results/amendment.toml").read_text(encoding="utf-8"))
    keep = ["hours", "lines_added", "lines_removed", "files_changed", "counting", "proofs_broken",
            "proofs_repaired", "manual_proofs_new", "machine_time_hours"]
    return {k: a[k] for k in keep if k in a}


# ------------------------------------------------------------------ properties (transcribed)
# One row per property: (Lean 4, Z3, clingo, Catala), FY 2082/83 phase 1 then FY 2083/84 amendment.
# Classes: P proved; R refuted with witness; B checked within a stated bound; N not attempted;
# "law" marks a refutation the arm attributes to the law (or to a rejected or pending reading), not to
# the encoding. Sources: <arm>/results/properties.toml and <arm>/amend-fy2083-84/results/properties.toml.
PROPERTIES = [
    ("C1", "L", "P", "P", "P", "—", ""),
    ("C2", "L", "R law (95 edges)", "R law (67 pairs)", "R law (67 pairs / 95 edges)", "—",
     "Z3 second encoder: R law (67 pairs). The 67 pairs are the ontology's C2 edges."),
    ("C3", "L", "R law (31 narrow, 23 broad)", "R law (31/23)", "R law (31/23)", "—",
     "Z3 second encoder: 29/23, following the reference before amendment 1."),
    ("C4", "L", "P; 95 exclusive pairs reported 'no rule'", "R law (67 pairs, no rule)", "P; 67 pairs reported 'no rule'", "—",
     "Z3 second encoder: R law, 101 pairs (adds 34 Sch7/Sch8 pairs). Same finding reported two ways; the 34 are an encoding difference."),
    ("F1a", "L", "P", "P; royalty split among units B", "B (pools to 10^15 - 1)", "B (4,009 pools)", ""),
    ("F1b", "L", "P (largest remainder); R under holder-keeps", "P / R holder-keeps; royalty split B", "B / R holder-keeps", "B / R holder-keeps",
     "Holder-keeps failures are the rounding convention, as the readers predicted."),
    ("F1c", "L", "P / R holder-keeps; royalty split B (pools 0-400)", "P / R holder-keeps; royalty split B", "B / R holder-keeps", "B / R holder-keeps", ""),
    ("F2a", "L", "P / P", "P / P", "B / B", "B / B", "clingo's bound is every income to Rs 10,001 lakh, by lakh blocks plus a hand argument."),
    ("F2b", "L", "P / P", "P / P", "P / P", "B / B", ""),
    ("F2c", "O", "P / P", "P / P", "B / B", "B / B", "Refuted only under the rejected tiers-exclusive reading (FY 2082/83)."),
    ("F2d", "O", "P / P; R law under pending readings", "P / P; R law", "B / B; R law", "B / B; R law",
     "Every arm: Rs 5,000 (FY 2082/83) and Rs 10,000 (FY 2083/84) cliff at the first-band edge under employment-only and literal-cliff."),
    ("F2e", "L", "P / P", "P / P", "B / B", "B / B", ""),
    ("F2f", "L", "P / P", "P / P", "P / P", "B / B", ""),
    ("F2g", "O", "P", "P (sensitivity case R)", "B (to Rs 10,001 lakh)", "B (14,613 incomes)",
     "All four: nobody pays more in FY 2083/84 under the adopted readings. Sensitivity: a couple with one exempt spouse can pay up to Rs 6,000 more if the open split question is answered differently in the two years (Lean, Z3, Catala)."),
]

VALIDITY = [
    "Z3 second encoder, 2 C answers (C-s11.2.h.19, C-s11.4.k.3): the reference said 29 narrow witnesses while the signed cases use 31. Counted as a reference error, not an encoding error (protocol amendment 1).",
    "clingo found a real encoding bug (the 36% surcharge kept applying above Rs 50 lakh) by comparing with the cases before it froze. The cases, not clingo's own checks, found it.",
    "clingo, amendment run: saw another arm's diff file names and line counts in the shared session scratchpad. It reports not using them and had finished its own amendment first. Future runs give each arm its own scratch folder.",
    "Catala, F2-fault-1: besides F2b, Catala's own runtime stopped with a conflict error, because clauses (a) and (b)-(e) both applied above Rs 5 lakh.",
    "Z3, amendment run: added a per-input totality check (136 proved) after its first run showed a property can hold vacuously when edited rules contradict. Reported separately; not counted in the phase-1 fault scores.",
    "Each arm counted its own amendment lines (method in amendment.toml). Phase-1 size is recounted here the same way for every arm.",
    "Arms were built by agents with the same packet and budget; one encoder per tool (two for Z3 on C). Effort is indicative (N = 1).",
]


def main():
    log("scoring starts")
    s = {"phase1": {}, "amendment": {}, "faults": {}, "size": {}, "time": {}}
    for arm in ARMS:
        log(f"{arm}: answers, faults, size")
        s["phase1"][arm] = phase1_answers(arm)
        s["faults"][arm] = faults(arm)
        s["size"][arm] = size(arm)
        s["time"][arm] = phase1_hours(arm)
    for arm in AMENDED:
        log(f"{arm}: amendment")
        s["amendment"][arm] = amendment_answers(arm) | {"cost": amendment_cost(arm)}
    log("random incomes")
    s["random"] = {
        "fy2082-83": random_agreement({a: PILOT / a / "results/random.tsv" for a in AMENDED}),
        "fy2083-84": random_agreement({a: PILOT / a / "amend-fy2083-84/results/random.tsv" for a in AMENDED}),
    }
    exe = PILOT / "lean/.lake/build/bin/lawslean"
    s["deployment"] = {"lean_executable_bytes": exe.stat().st_size if exe.exists() else None}
    (HERE / "scores.json").write_text(json.dumps(s, indent=1, ensure_ascii=False, default=list) + "\n", encoding="utf-8")
    (HERE / "comparison.md").write_text(report(s), encoding="utf-8")
    log("wrote results/scores.json and results/comparison.md")


def report(s):
    pf = planted()
    L = ["# Method pilot: comparison of the arms", "",
         "Generated by `score.py` from the arms' result files and the signed cases. Do not edit by hand.",
         "Protocol: `docs/decisions/2026-12-15-method-pilot-protocol.md`, sections 8 and 9.", "",
         "## 1. Fidelity on the signed cases", "",
         "| Arm | Slices | Entries | Correct | of which unsettled | wording only | Incorrect | Unsupported | Missing |",
         "|---|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        n = s["phase1"][arm]
        L.append(f"| {NAMES[arm]} | {SLICES[arm].replace('CF', 'C, F1, F2').replace('F', 'F1, F2') if SLICES[arm] != 'CF' else 'C, F1, F2'} "
                 f"| {n['entries']} | {n['correct']} | {n['correct_unsettled']} | {n['wording_only']} | {n['incorrect']} "
                 f"| {n['unsupported']} | {n['missing']} |")
    bad = {a: s['phase1'][a]['incorrect_ids'] for a in ARMS if s['phase1'][a]['incorrect_ids']}
    if bad:
        L += ["", "Incorrect: " + "; ".join(f"{NAMES[a]}: {', '.join(v)}" for a, v in bad.items()) + " (see validity notes)."]
    L += ["", "\"Wording only\": both the case and the arm say the text gives no single answer; only the explanation differs.", "",
          "### After the FY 2083/84 amendment", "",
          "| Arm | FY 2083/84 entries | Correct | Incorrect | FY 2082/83 rerun correct |", "|---|---|---|---|---|"]
    for arm in AMENDED:
        a, b = s["amendment"][arm]["fy2083-84"], s["amendment"][arm]["fy2082-83 rerun"]
        L.append(f"| {NAMES[arm]} | {a['entries']} | {a['correct']} | {a['incorrect']} | {b['correct']} of {b['entries']} |")
    L += ["", "### Agreement on 10,000 random incomes × 8 statuses (no oracle)", "", "| Pair | FY 2082/83 rows differing | FY 2083/84 rows differing |", "|---|---|---|"]
    for pair in s["random"]["fy2082-83"]:
        L.append(f"| {pair} | {s['random']['fy2082-83'][pair]['differ']} of {s['random']['fy2082-83'][pair]['rows']} "
                 f"| {s['random']['fy2083-84'][pair]['differ']} of {s['random']['fy2083-84'][pair]['rows']} |")
    L += ["", "## 2. Properties", "",
          "P proved for all inputs · B checked within a stated bound · R refuted with a replayable witness · "
          "\"law\": the arm traces the failure to the law or to a rejected or pending reading. Fiscal rows: FY 2082/83 / FY 2083/84. "
          "Transcribed from each arm's `properties.toml`.", "",
          "| Property | Kind | Lean 4 | Z3 | clingo | Catala | Note |", "|---|---|---|---|---|---|---|"]
    for row in PROPERTIES:
        L.append("| " + " | ".join(row) + " |")
    L += ["", "## 3. Seeded faults", "",
          "Detected: by any property or case. Property: by a property check (the arm's own claim). "
          "Planted: the properties the fault was designed to trip (`cases/faults.toml`, not shown to the arms).", "",
          "| Fault | Planted | " + " | ".join(NAMES[a] for a in ARMS) + " |", "|---|---|" + "---|" * len(ARMS)]
    for fid, f in pf.items():
        cells = []
        for arm in ARMS:
            r = s["faults"][arm].get(fid)
            cells.append("—" if r is None else ("missed" if not r[0] else (", ".join(r[1]) if r[1] else "cases only")))
        L.append(f"| {fid} | {', '.join(f['detected_by'])} | " + " | ".join(cells) + " |")
    L.append("| **Detected** | | " + " | ".join(
        f"{sum(v[0] for v in s['faults'][a].values())} of {len(s['faults'][a])}" for a in ARMS) + " |")
    L.append("| **By a property** | | " + " | ".join(
        f"{sum(bool(v[1]) for v in s['faults'][a].values())} of {len(s['faults'][a])}" for a in ARMS) + " |")
    L += ["", "## 4. Effort and size", "",
          "Code lines are non-blank, non-comment lines, counted the same way for every arm (Catala: lines inside code blocks only). "
          "Hours are wall-clock from the first effort-log entry to the freeze.", "",
          "| Arm | Hours to freeze | Law | Properties | Glue | Generated data |", "|---|---|---|---|---|---|"]
    for arm in ARMS:
        z, t = s["size"][arm], s["time"][arm]
        L.append(f"| {NAMES[arm]} | {t['hours_to_freeze']} | {z['law']} | {z['properties']} | {z['glue']} | {z['generated']} |")
    L += ["", "### Amendment (FY 2083/84)", "", "| Arm | Hours | Lines added / removed | Files | Counting | Proofs |", "|---|---|---|---|---|---|"]
    for arm in AMENDED:
        c = s["amendment"][arm]["cost"]
        proofs = (f"{c['proofs_broken']} broken, {c['proofs_repaired']} repaired; new manual: {c['manual_proofs_new']}"
                  if "proofs_broken" in c else "—")
        L.append(f"| {NAMES[arm]} | {c['hours']} | {c['lines_added']} / {c['lines_removed']} | {c['files_changed']} "
                 f"| {str(c.get('counting', '')).replace('|', '/')[:160]} | {proofs} |")
    exe = s["deployment"]["lean_executable_bytes"]
    L += ["", "## 5. Deployment", "",
          f"- Lean 4: native executable {exe:,} bytes (the arm reports 603 KB stripped and gzipped), all cases in 0.25 s. No browser build yet."
          if exe else "- Lean 4: executable not built in this checkout.",
          "- Z3, clingo, Catala: run through Python or the interpreter; no browser build was attempted in the pilot.", "",
          "## 6. Validity notes", ""] + [f"- {v}" for v in VALIDITY]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
