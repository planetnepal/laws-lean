"""Every finding on the Phase 0 chapter, with what it rests on and the witness that shows it.

The findings and their labels are the gold set's (app/rulesolve/gold.py): each checker's own report
on the real rules under the adopted readings, labelled from the existing sign-offs. This module adds,
for each finding, what a reader needs to check it:

  witness     the conflict (C2), the uncovered function (C3) or the input with no answer (F1)
  status      formal        every rule it rests on is formal and every reading is signed
              heuristic     it rests on a draft rule or a reading not yet signed
              llm-suggested it rests on a rule an LLM suggested and nobody has signed
  confidence  high    genuine, and every checker that covers its class reports it
              medium  genuine with one checker silent, or not yet labelled with the checkers agreeing
              low     otherwise
  agreement   which checkers report it, of those that cover the class (Catala covers F1 and F2)
"""

from __future__ import annotations

from pathlib import Path
import tomllib

from app.rulesolve import catala_check, clingo_c, gold, z3_f1
from app.rulespec.validate import load_corpus

ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "data/rules/np"
RECONCILE = ROOT / "experiments/method-pilot/reference/reconcile.toml"
COVERS = {"C2": ["lean", "clingo"], "C3": ["lean", "clingo"], "F1": ["lean", "z3", "catala"], "F2": ["lean", "z3", "catala"]}
CHECKERS = ["lean", "z3", "clingo", "catala"]


def rule_files(rules: Path = RULES) -> dict:
    files, _ = load_corpus(rules)
    return {f.id: f for f in files}


def readings() -> dict[str, dict]:
    """Every reading the encodings depend on: the question, whether it is signed, and the alternatives."""
    out = {}
    for d in tomllib.loads(RECONCILE.read_text(encoding="utf-8"))["dispute"]:
        out[d["id"]] = {"id": d["id"], "title": d.get("title", ""), "question": d.get("question", ""),
                        "status": "pending", "decision": None, "note": ""}
    signoffs = tomllib.loads(gold.SIGNOFFS.read_text(encoding="utf-8"))["signoff"]
    for s in signoffs:
        if s["id"].startswith("dispute:"):
            k = s["id"].split(":", 1)[1]
            r = out.setdefault(k, {"id": k, "title": "", "question": "", "status": "pending", "decision": None, "note": ""})
            r.update(status=s["status"], decision=s.get("decision"), note=s.get("note", ""))
    return dict(sorted(out.items()))


def status_of(f: dict) -> str:
    rules, rd = f["rests_on"]["rules"].values(), f["rests_on"]["readings"].values()
    if any(s == "llm-suggested" for s in rules):
        return "llm-suggested"
    if all(s == "formal" for s in rules) and all(s == "signed" for s in rd):
        return "formal"
    return "heuristic"


def confidence_of(f: dict) -> str:
    cover = f.get("checkers_covering") or COVERS[f["class"]]
    agree = all(c in f["reported_by"] for c in cover)
    if f["label"] == "genuine":
        return "high" if agree else "medium"
    if f["label"] == "not yet labelled" and agree:
        return "medium"
    return "low"


def _edge_confidence(rf) -> str | None:
    for r in rf.rules if rf else []:
        args = getattr(r.head, "args", ())
        if len(args) == 3:
            return str(args[2])
    return None


def collect(found: dict | None = None) -> dict:
    """Run the three checkers' finding queries (Lean, Z3, clingo) and return findings with witnesses."""
    data = clingo_c.Data()
    P = clingo_c.properties(data)
    sens = 0
    if found is None:
        z3f, sens = gold.z3_findings()
        found = {"lean": gold.lean_findings(), "z3": z3f, "clingo": gold.clingo_findings(data, P)}
        if catala_check.available():
            found["catala"] = catala_findings()
    findings = gold.build(data, P, found)
    files = rule_files()
    conf = {c["edge_rule"].split("#")[0].rsplit(".", 1)[1]: c
            for c in clingo_c.conflicts(P["narrow"], data) if "edge_rule" in c}
    why = {}
    for leaf, reader in P["narrow"]["why_uncovered"]:
        why.setdefault(leaf, []).append(reader.removeprefix('reader("').removesuffix('")'))
    broad = {a[0] for a in P["broad"]["c3_fail"]}
    gaps = _f1_gaps()
    for f in findings:
        cls, key = f["class"], f["finding"]
        if cls == "C2":
            c = conf.get(key)
            edge = data.edge.get(key, "").split("#")[0]
            f["witness"] = {"kind": "conflict", "edge_rule": edge or None,
                            "edge_confidence": _edge_confidence(files.get(edge)),
                            **({k: c[k] for k in ("item", "level", "rule", "other_item", "other_level", "other_rule", "why")} if c else {})}
        elif cls == "C3":
            f["witness"] = {"kind": "uncovered", "function": key, "uncovered_under": ["narrow"] + (["broad"] if key in broad else []),
                            "found_by_reading_of": sorted(set(why.get(key, [])))}
        elif cls == "F1":
            f["witness"] = {"kind": "no answer", "inputs": gaps.get(key, [])}
        f["status"] = status_of(f)
        f["confidence"] = confidence_of(f)
        f["checkers_covering"] = COVERS[cls]
        f["id"] = f"{cls}-{key}".replace(" ", "-")
    checkers = [c for c in CHECKERS if c in found]
    for f in findings:
        f["checkers_covering"] = [c for c in COVERS[f["class"]] if c in found]
        f["confidence"] = confidence_of(f)
    return {"findings": findings, "precision": gold.precision(findings, checkers), "sensitivity_queries": sens,
            "readings": readings()}


def _f1_gaps() -> dict[str, list]:
    from app.rulesolve.lean_backend import load_cases
    from app.rulesolve.z3_check import f1_totality
    out: dict[str, list] = {}
    T1 = z3_f1.tables(RULES / "f1")
    for r in f1_totality(T1, [c for _, c in load_cases(["f1.jsonl"])]):
        if r["total"] is False and r.get("provision") == "s7.2":
            i = r["input"]
            for key, col in (("s7.2 empty local column", "affected_locals"), ("s7.2 empty province column", "affected_provinces")):
                if not i.get(col):
                    out.setdefault(key, []).append({"input": i, "readings": r["readings"], "no_answer_for": r.get("no_answer_for")})
    return out


def catala_findings() -> dict[str, set]:
    """F1: Catala's answer when a royalty column has no affected unit (IGFA s7(2), Schedule 4)."""
    catala_check.ensure_built()
    out: dict[str, set] = {"F1": set()}
    for key, inp in (("s7.2 empty local column", {"affected_locals": {}, "affected_provinces": {"P1": 1}}),
                     ("s7.2 empty province column", {"affected_locals": {"L1": 1}, "affected_provinces": {}})):
        qs, names = catala_check.f1_queries({"provision": "s7.2", "pool": 100, **inp}, {})
        res = catala_check.catala(catala_check.F1_SRC, "Batch", {"queries": qs})
        if "_error" in res:
            raise RuntimeError(f"Catala F1 failed: {res['_error'][-800:]}")
        if any("unsettled" in catala_check.f1_outcome(r["answer"], names, "s7.2") for r in res["results"]):
            out["F1"].add(key)
    return out
