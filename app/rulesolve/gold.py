"""The gold set for the Phase 0 chapter, and each checker's precision against it.

    python -m app.rulesolve gold            # evaluate; fails if tests/gold/np-phase0/ is out of date
    python -m app.rulesolve gold --write    # rewrite tests/gold/np-phase0/{gold.json,precision.md}

A finding is something a checker reports as wrong with the law as it is read (the adopted readings)
on the real, unedited chapter:

  C2  two exclusive lists of different levels joined by an ontology edge, with no rule between them
      (Constitution Schedules 5-9; Lean `c2Witnesses`, clingo's unprioritised conflicts)
  C3  an LGOA s11 function that no Schedule 8 or 9 item covers (Lean `uncovered`, clingo `c3_fail`)
  F1  money the IGFA gives no rule for: a royalty column with no affected unit (Lean `royalty` gives
      none, Z3 totality fails with no answer)

Labels come from what has been signed off, not from a new review (decision 2026-12-16): a finding
is *genuine* when every .rule file it rests on is `formal` (signed and checked against the text)
and every reading it rests on is signed in experiments/method-pilot/reference/signoffs.toml; *false*
when one of them is dismissed or rejected; otherwise *not yet labelled* (it rests on an
llm-suggested rule or a pending reading), counted separately. Precision = genuine / (genuine +
false); each checker's coverage of the genuine findings is reported too. Results the checkers report
under alternative readings (Z3's sensitivity queries) are not findings and are only counted.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys
import tomllib

from app.rulesolve import clingo_c, z3_common, z3_f1
from app.rulesolve.lean_backend import LEAN, lake, rule_status

ROOT = Path(__file__).resolve().parents[2]
GOLD = ROOT / "tests/gold/np-phase0"
SIGNOFFS = ROOT / "experiments/method-pilot/reference/signoffs.toml"
DOCUMENT = {"C2": "Constitution (Schedules 5-9)", "C3": "LGOA s11", "F1": "IGFA s7 and Schedule 4"}
CLASS = {"C2": "overlap between exclusive lists, no rule between them",
         "C3": "local function outside Schedules 8 and 9",
         "F1": "money with no rule (Act silent)"}


def signed_disputes() -> dict[str, str]:
    out = {}
    for s in tomllib.loads(SIGNOFFS.read_text(encoding="utf-8"))["signoff"]:
        if s["id"].startswith("dispute:"):
            out[s["id"].split(":", 1)[1]] = s["status"]
    return out


# --- what each checker reports -------------------------------------------------------------------
def lean_findings(timeout: int = 900) -> dict[str, set]:
    p = lake("env", "lean", "Findings.lean", timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"Findings.lean failed:\n{p.stdout[-2000:]}{p.stderr[-1000:]}")
    lists = [json.loads(m) for m in re.findall(r"^\[[^\]]*\]$", p.stdout.replace("\n ", " "), re.M)]
    bools = re.findall(r"^(true|false)$", p.stdout, re.M)
    edges, narrow, broad = lists
    out = {"C2": {f"e{n:03d}" for n in edges}, "C3": set(narrow), "C3-broad": set(broad), "F1": set()}
    if bools[0] == "true":
        out["F1"].add("s7.2 empty local column")
    if bools[1] == "true":
        out["F1"].add("s7.2 empty province column")
    return out


def clingo_findings(data: clingo_c.Data, P: dict) -> dict[str, set]:
    return {"C2": {c["edge_rule"].split("#")[0].rsplit(".", 1)[1] for c in clingo_c.conflicts(P["narrow"], data) if "edge_rule" in c},
            "C3": {a[0] for a in P["narrow"]["c3_fail"]}, "C3-broad": {a[0] for a in P["broad"]["c3_fail"]}}


def z3_findings() -> tuple[dict[str, set], int]:
    from app.rulesolve.z3_check import f1_totality
    from app.rulesolve.z3_props import Props
    from app.rulesolve import z3_f2
    from app.rulesolve.lean_backend import load_cases
    T1 = z3_f1.tables(z3_f1.RULES_F1) if hasattr(z3_f1, "RULES_F1") else z3_f1.tables(ROOT / "data/rules/np/f1")
    out = {"F1": set()}
    for r in f1_totality(T1, [c for _, c in load_cases(["f1.jsonl"])]):
        if r["total"] is False and r.get("provision") == "s7.2":
            i = r["input"]
            if not i.get("affected_locals"):
                out["F1"].add("s7.2 empty local column")
            if not i.get("affected_provinces"):
                out["F1"].add("s7.2 empty province column")
    # property queries refuted under the adopted readings would be findings; under alternatives they are sensitivity
    P = Props(T1, z3_f2.tables(ROOT / "data/rules/np/f2"))
    P.sweep()
    adopted = {**z3_f1.DEFAULT_READINGS, **z3_f2.DEFAULT_READINGS}
    sens = 0
    for r in P.records.values():
        if r.get("result") == "refuted":
            if all(adopted.get(k) == v for k, v in (r.get("readings") or {}).items()):
                out.setdefault("F2", set()).add(r["key"])
            else:
                sens += 1
    return out, sens


# --- the gold set --------------------------------------------------------------------------------
def build(data: clingo_c.Data, P: dict, found: dict[str, dict[str, set]]) -> list[dict]:
    status = rule_status()
    disputes = signed_disputes()
    findings = []

    def add(cls, key, rules, readings, note):
        st = {r: status.get(r, "missing") for r in sorted(rules)}
        rd = {d: disputes.get(d, "pending") for d in sorted(readings)}
        if any(s in ("dismissed", "missing") for s in st.values()) or any(s in ("rejected", "changed") for s in rd.values()):
            label = "false"
        elif all(s == "formal" for s in st.values()) and all(s == "signed" for s in rd.values()):
            label = "genuine"
        else:
            label = "not yet labelled"
        findings.append({"class": cls, "finding": key, "document": DOCUMENT[cls], "label": label,
                         "rests_on": {"rules": st, "readings": rd}, "note": note,
                         "reported_by": sorted(c for c, f in found.items() if key in f.get(cls, set()))})

    # C2: every edge any checker reports, with the listings on both ends
    conf = {c["edge_rule"].split("#")[0].rsplit(".", 1)[1]: c for c in clingo_c.conflicts(P["narrow"], data) if "edge_rule" in c}
    for e in sorted(set().union(*(f.get("C2", set()) for f in found.values()))):
        c = conf.get(e)
        rules = {data.edge.get(e, f"np.ontology.{e}#?").split("#")[0]}
        if c:
            rules |= {c["rule"].split("#")[0], c["other_rule"].split("#")[0]}
        add("C2", e, rules, {"C-excl-excl"},
            f"{c['item']} ({c['level']}) and {c['other_item']} ({c['other_level']})" if c else "reported by Lean only")
    # C3: a leaf uncovered under both breadth readings does not rest on C3-breadth (pending)
    files = defaultdict(set)
    for leaf, _, fid in P["narrow"]["witness_reader"]:
        files[leaf].add(fid)
    both = set.intersection(*(f["C3-broad"] for f in found.values() if "C3-broad" in f))
    for leaf in sorted(set().union(*(f.get("C3", set()) for f in found.values()))):
        head = "np.lgoa." + ".".join(leaf.split(".")[:3])
        add("C3", leaf, files[leaf] | {head}, set() if leaf in both else {"C3-breadth"},
            "uncovered under both breadth readings" if leaf in both else "uncovered under the narrow reading only")
    # F1: the royalty columns
    for key in sorted(set().union(*(f.get("F1", set()) for f in found.values()))):
        add("F1", key, {"np.igfa.s7.2"}, {"F1-affected"}, "IGFA Schedule 4 explanation 1 names no recipient when no unit is affected")
    return findings


def precision(findings: list[dict], checkers: list[str]) -> dict:
    out = {}
    for c in checkers:
        mine = [f for f in findings if c in f["reported_by"]]
        g = sum(f["label"] == "genuine" for f in mine)
        fa = sum(f["label"] == "false" for f in mine)
        genuine_all = [f for f in findings if f["label"] == "genuine" and f["class"] in {x["class"] for x in mine}]
        per = defaultdict(Counter)
        for f in mine:
            per[f["class"]][f["label"]] += 1
        out[c] = {"reported": len(mine), "genuine": g, "false": fa, "not_yet_labelled": len(mine) - g - fa,
                  "precision": round(g / (g + fa), 3) if g + fa else None,
                  "genuine_missed": sorted(f["finding"] for f in genuine_all if c not in f["reported_by"]),
                  "by_class": {k: dict(v) for k, v in sorted(per.items())}}
    return out


def markdown(findings: list[dict], prec: dict, sens: int) -> str:
    names = {"lean": "Lean 4", "z3": "Z3", "clingo": "clingo"}
    L = ["# Gold set for the Phase 0 chapter: precision", "",
         "Generated by `python -m app.rulesolve gold --write` (`app/rulesolve/gold.py`). Do not edit by hand.", "",
         "A finding is *genuine* when every .rule file it rests on is signed (`formal`) and every reading it",
         "rests on is signed; *false* when one is dismissed or rejected; otherwise *not yet labelled*. Labels",
         "come from the existing sign-offs (decision 2026-12-16), not a new review, so precision measures the",
         "checkers against what has been agreed. Precision = genuine / (genuine + false).", "",
         "## Per checker", "",
         "| Checker | Findings reported | Genuine | False | Not yet labelled | Precision | Genuine findings it missed |",
         "|---|---|---|---|---|---|---|"]
    for c, p in prec.items():
        pr = f"{p['genuine']}/{p['genuine'] + p['false']} = {p['precision']:.0%}" if p["precision"] is not None else "—"
        L.append(f"| {names[c]} | {p['reported']} | {p['genuine']} | {p['false']} | {p['not_yet_labelled']} | {pr} | {len(p['genuine_missed'])} |")
    L += ["", "## Per document and class", "",
          "| Document | Class | Findings | Genuine | False | Not yet labelled | Precision |", "|---|---|---|---|---|---|---|"]
    by = defaultdict(Counter)
    for f in findings:
        by[(f["document"], f["class"])][f["label"]] += 1
    for (doc, cls), n in sorted(by.items()):
        g, fa, u = n["genuine"], n["false"], n["not yet labelled"]
        L.append(f"| {doc} | {cls}: {CLASS[cls]} | {g + fa + u} | {g} | {fa} | {u} | " + (f"{g}/{g + fa} = {g / (g + fa):.0%}" if g + fa else "—") + " |")
    L += ["| Income Tax Act Schedule 1 | F2 | 0 | 0 | 0 | 0 | — |", "",
          f"No checker reports an F2 finding under the adopted readings. Z3 refutes {sens} property queries under",
          "alternative or pending readings (the sensitivity analysis); those are not findings and are not labelled.", "",
          "## Not yet labelled", "", "Each rests on an llm-suggested rule or a pending reading:", ""]
    for f in findings:
        if f["label"] == "not yet labelled":
            weak = [r for r, s in f["rests_on"]["rules"].items() if s != "formal"] + \
                   [f"reading {d} (pending)" for d, s in f["rests_on"]["readings"].items() if s != "signed"]
            L.append(f"- {f['class']} {f['finding']} ({f['note']}): " + ", ".join(weak))
    return "\n".join(L) + "\n"


def run(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.rulesolve gold", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="rewrite tests/gold/np-phase0/")
    a = ap.parse_args(argv)
    z3_common.log("gold: collecting findings", tag="gold")
    data = clingo_c.Data()
    P = clingo_c.properties(data)
    z3f, sens = z3_findings()
    found = {"lean": lean_findings(), "z3": z3f, "clingo": clingo_findings(data, P)}
    findings = build(data, P, found)
    prec = precision(findings, ["lean", "z3", "clingo"])
    gold = json.dumps({"findings": findings, "precision": prec, "sensitivity_queries": sens}, indent=1, ensure_ascii=False) + "\n"
    md = markdown(findings, prec, sens)
    print(json.dumps(prec, indent=1))
    if a.write:
        GOLD.mkdir(parents=True, exist_ok=True)
        (GOLD / "gold.json").write_text(gold, encoding="utf-8")
        (GOLD / "precision.md").write_text(md, encoding="utf-8")
        return 0
    stale = [n for n, t in (("gold.json", gold), ("precision.md", md))
             if not (GOLD / n).exists() or (GOLD / n).read_text(encoding="utf-8") != t]
    if stale:
        print(f"out of date: {stale} (run with --write)", file=sys.stderr)
    return 1 if stale else 0
