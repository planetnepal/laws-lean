"""The clingo checker for the competence slice (C): Constitution art57-58, Schedules 5-9, LGOA s11.

Ported from the method pilot's clingo arm (experiments/method-pilot/clingo/). The encoding is
asp/c.lp (defaults, the art58 residual power, overlaps through the matter ontology, validity of a
law and priority between levels, under stable-model semantics); its data is generated here from
data/rules/np/c/*.rule, the same facts the Lean data is generated from, and every fact keeps the id
of its .rule file so that answers and conflicts name the rules they rest on. The priority rules in
force are asp/priority.lp; the readings asp/readings.lp, replaced per case entry.

    python -m app.rulesolve clingo                     # every signed C case, C1-C4, conflicts, agreement with Lean
    python -m app.rulesolve clingo --priority FILE     # another set of priority rules (a fixture)

Checks: every signed C entry (or the given cases) is answered and compared with `expected` and with
the Lean backend's answer; C1-C4 and the data checks are compared with what the Lean theorems state;
every conflict no priority rule resolves is reported with the rules on both sides.
Exit code: 0 when everything holds, 1 when a check fails, 2 on bad input.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
import time

import clingo

from app.rulesolve import lean_gen
from app.rulesolve.lean_gen import ROOT, RULES_C
from app.rulespec.model import Atom, Compound
from app.rulespec.validate import has_errors, load_corpus
from app.rulesolve import z3_common

ASP = Path(__file__).resolve().parent / "asp"
ENCODING = ASP / "c.lp"
PRIORITY = ASP / "priority.lp"
READINGS = ASP / "readings.lp"
LOG = ROOT / "app/rulesolve/.runs/clingo.log"
C_FILES = ["c-matters.jsonl", "c-functions.jsonl", "c-laws.jsonl"]
LEVEL_ORDER = {"federation": 0, "province": 1, "local": 2}
VERDICT = {"valid": {"law": "valid"}, "invalid": {"law": "invalid"},
           "void_pro_tanto": {"law": "invalid to the extent of the conflict"},
           "no_rule": {"law": "no rule settles the conflict"},
           "unsettled": {"unsettled": "depends on where the split between the levels is drawn"}}


def log(msg: str) -> None:
    z3_common.log(msg, tag="clingo")


def rname(x: str) -> str:
    """A dispute or alternative name as a clingo constant: C2-s11.7 -> c2_s11_7."""
    return re.sub(r"[^a-z0-9]+", "_", x.lower()).strip("_")


def q(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


# --- data: .rule facts -> clingo facts, with the rule ids ------------------------------------------------
class Data:
    def __init__(self, directory: Path = RULES_C):
        files, issues = load_corpus(directory)
        if has_errors(issues):
            raise ValueError("invalid .rule files:\n" + "\n".join(str(i) for i in issues if i.severity == "error"))
        self.listing: dict[tuple[str, str], str] = {}     # (item, level) -> rule id
        self.edge: dict[str, str] = {}                     # edge id -> rule id
        self.status: dict[str, str] = {}                   # file id -> status
        lines, items = [], {}
        for rf in sorted(files, key=lambda f: f.header["id"]):
            fid = rf.header["id"]
            self.status[fid] = rf.header.get("status", "draft")
            for r in rf.rules:
                a = r.head
                if r.conditions or not isinstance(a, Atom):
                    raise ValueError(f"{rf.path}: {r.label} is not a plain fact")
                rid = f"{fid}#{r.label}"
                p, args = a.predicate, a.args
                if p == "listed":
                    i = self._item(args[0])
                    items[i] = f"sch{args[0].args[0].name}"
                    lines.append(f"listed_level({q(i)}, {args[1].name}).")
                    self.listing[(i, args[1].name)] = rid
                elif p in ("overlaps", "same", "broader"):
                    e = fid.rsplit(".", 1)[1]
                    lines.append(f"edge({q(e)}, {p}, {q(self._item(args[0]))}, 0, {q(self._item(args[1]))}, 0, {args[2].name}).")
                    self.edge[e] = rid
                elif p == "function":
                    leaf, head = args[0].name.replace("_", "."), args[1].name.replace("_", ".")
                    lines.append(f"function({q(leaf)}, {q(head)}, s11_{head.split('.')[1]}).")
                elif p in ("names", "names_reader_a", "names_reader_b"):
                    tag = {"names": "adopted", "names_reader_a": "reader_a_only", "names_reader_b": "reader_b_only"}[p]
                    lines.append(f"heading_item({q(args[0].name.replace('_', '.'))}, {q(self._item(args[1]))}, {tag}).")
                elif p in ("uncovered", "uncovered_reader_a", "uncovered_reader_b"):
                    leaf = args[0].name.replace("_", ".")
                    for rd in (("reader_a", "reader_b") if p == "uncovered" else (f"reader_{p[-1]}",)):
                        lines.append(f"witness_reader({q(leaf)}, {rd}, {q(fid)}).")
                else:
                    raise ValueError(f"{rf.path}: unknown predicate {p}")
        lines += [f"item({q(i)}, {s})." for i, s in sorted(items.items())]
        self.text = "\n".join(lines) + "\n"
        self.items = items

    @staticmethod
    def _item(t) -> str:
        assert isinstance(t, Compound) and t.functor == "item", t
        return f"sch{t.args[0].name}.{t.args[1].name}"


def readings_text(overrides: dict | None) -> str:
    ov = {rname(k): rname(v) for k, v in (overrides or {}).items()}
    out = []
    for ln in READINGS.read_text(encoding="utf-8").splitlines():
        m = re.match(r"reading\((\w+),\s*(\w+)\)\.", ln)
        if m and m.group(1) in ov:
            ln = f"reading({m.group(1)}, {ov.pop(m.group(1))})."
        out.append(ln)
    return "\n".join(out + [f"reading({k}, {v})." for k, v in ov.items()]) + "\n"


def _py(sym):
    if sym.type == clingo.SymbolType.Number:
        return sym.number
    if sym.type == clingo.SymbolType.String:
        return sym.string
    if sym.type == clingo.SymbolType.Function and not sym.arguments:
        return sym.name
    return str(sym)


def solve(data: Data, readings: dict | None = None, laws: str = "", priority: Path = PRIORITY, timeout: int = 300):
    """The stable model (there is exactly one: the program is stratified) as {predicate: [args]}."""
    ctl = clingo.Control(["--warn=none", "--models=0"])
    ctl.load(str(ENCODING))
    ctl.load(str(priority))
    ctl.add("base", [], data.text + readings_text(readings) + laws)
    ctl.ground([("base", [])])
    models = []
    with ctl.solve(yield_=True, async_=True) as h:
        while True:
            h.resume()
            if not h.wait(timeout):
                h.cancel()
                raise TimeoutError("clingo solve timeout")
            m = h.model()
            if m is None:
                break
            models.append(m.symbols(atoms=True))
    if len(models) != 1:
        raise RuntimeError(f"expected one stable model, got {len(models)}")
    A = defaultdict(list)
    for s in models[0]:
        A[s.name].append(tuple(_py(a) for a in s.arguments))
    return A


# --- cases -------------------------------------------------------------------------------------------
def law_facts(case: dict) -> str:
    """A C-law case's input as facts, read the way the Lean backend reads it (lean_backend.case_line)."""
    from app.rulesolve.lean_backend import _other_law
    i, w = case["input"], rname(case["id"])
    out = [f"law({w}).", f"enacted_by({w}, {i['enacted_by']})."]
    for m in i["matters"]:
        out.append(f"regulates({w}, {q(m)}).")
    if not i["matters"]:                         # a subject no list names
        out += [f"subject(subj_{w}).", f"regulates({w}, subj_{w})."]
        if "LGOA" in i.get("law", ""):
            out.append(f"via_function({w}, lgoa_s11).")
    other = _other_law(i.get("other_law", "none"))
    if other != "none":
        level, basis, conflicts = other.split("|")
        out.append(f"other_law({w}, {level}, {q(basis) if basis != '-' else 'none'}, {'conflicts' if conflicts == '1' else 'no_conflict'}).")
    if re.search(r"(?<!no )delegating law", i.get("other_law", "")):
        out.append(f"delegating_law({w}).")
    return "\n".join(out) + "\n"


def answer(case: dict, A: dict, data: Data) -> tuple[dict, str]:
    i = case["input"]
    if "matter" in i:
        m, L = i["matter"], i["level"]
        g = [a for a in A["grant"] if a[0] == L and a[1] == m]
        if g:
            ys = sorted({a[2] for a in A["yields_to"] if a[0] == L and a[1] == m}, key=LEVEL_ORDER.get)
            return ({"power_from_this_item": True, "kind": g[0][2], "yields_to": ys},
                    f"grant from {g[0][3]} ({data.listing.get((m, L))})")
        ov = sorted({a[2] for a in A["overlap_power"] if a[0] == m and a[1] == L})
        return {"power_from_this_item": False, "overlapping_items_that_give_power": ov}, ""
    if "function" in i:
        f = i["function"]
        cov = any(a[0] == f for a in A["covered"])
        why = [a[1] for a in A["covered_by"] if a[0] == f] if cov else [a[1] for a in A["why_uncovered"] if a[0] == f]
        return {"covered": cov}, ("covered by " if cov else "uncovered: ") + ", ".join(map(str, why))
    if "enacted_by" in i:
        w = rname(case["id"])
        v = [a[1] for a in A["verdict"] if a[0] == w]
        why = sorted(f"{a[1]}:{a[2]}" for a in A["why"] if a[0] == w)
        return VERDICT[v[0]], "; ".join(why)
    raise ValueError(f"{case.get('id')}: not a C case (no matter, function or enacted_by)")


def answers(cases: list[tuple[str | None, dict]], data: Data, priority: Path = PRIORITY) -> list[dict]:
    """Every expected entry (or each of `readings`) of the cases. One model per reading set; the laws
    of all C-law cases are added together (each law's atoms depend only on its own facts)."""
    laws = "".join(law_facts(c) for _, c in cases if "enacted_by" in c["input"])
    cache, out = {}, []
    for _, case in cases:
        for e in case.get("expected") or [{"readings": r} for r in case.get("readings", [{}])]:
            k = json.dumps(e["readings"], sort_keys=True)
            if k not in cache:
                cache[k] = solve(data, e["readings"], laws, priority)
            o, note = answer(case, cache[k], data)
            rec = {"id": case["id"], "readings": e["readings"], "outcome": o, "note": note}
            if "outcome" in e:
                from app.rulesolve.z3_check import _same
                rec["expected"], rec["correct"] = e["outcome"], _same(e["outcome"], o)
            out.append(rec)
    return out


# --- C1-C4, unprioritised conflicts, and the Lean theorems ------------------------------------------------
def properties(data: Data, priority: Path = PRIORITY) -> dict:
    out = {}
    for name, rd in (("narrow", {}), ("broad", {"C3-breadth": "broad"})):
        A = solve(data, rd, priority=priority)
        out[name] = A
    return out


def conflicts(A: dict, data: Data) -> list[dict]:
    """Every conflict no priority rule resolves, with the rules on both sides."""
    out = []
    for i, l1, j, l2, via in sorted(set(A["unprioritised"])):
        rec = {"item": i, "level": l1, "rule": data.listing.get((i, l1)),
               "other_item": j, "other_level": l2, "other_rule": data.listing.get((j, l2))}
        if via == "concurrent":
            rec["why"] = "concurrent item: no priority rule in force between these two levels"
        else:
            e = re.fullmatch(r'edge\("?([^")]+)"?\)', via).group(1)
            fid = data.edge[e].split("#")[0]
            rec.update(why="two exclusive listings joined by an ontology edge; no rule between them (C-excl-excl = gap)",
                       edge_rule=data.edge[e], edge_status=data.status[fid])
        out.append(rec)
    return out


LEAN_C = "LawsLean.C."


def lean_claims(P: dict, data: Data) -> list[tuple[str, str, bool]]:
    """(theorem, what was compared, agrees) for every C theorem of the Lean backend."""
    n, b = P["narrow"], P["broad"]
    c2 = n["c2_fail"]
    pairs = {(a[2], a[3]) for a in c2}
    sizes = [sum(1 for s in data.items.values() if s == f"sch{k}") for k in (5, 6, 7, 8, 9)]
    unc = lambda A: {a[0] for a in A["c3_fail"]}  # noqa: E731
    wit = defaultdict(set)
    for leaf, rd, _ in n["witness_reader"]:
        wit[rd].add(leaf)
    probe = sorted(a[0] for a in n["power"] if a[1] == "probe_unlisted")
    listed_fail = [a[0] for a in n["c1_fail"] if a[0] in data.items]
    C = [
        ("ontology_levels_match_art57", "every item's listed levels are its schedule's levels", not n["level_mismatch"]),
        ("schedule_sizes", f"items per schedule 5-9 = {sizes}, Lean [35, 21, 25, 22, 15]", sizes == [35, 21, 25, 22, 15]),
        ("edges_between_items", "every edge joins two listed items", not n["bad_edge"]),
        ("c1_listed", "every listed item has a competent level", not listed_fail),
        ("c1_unlisted", f"a subject no list names: {probe}, Lean [federation]", probe == ["federation"]),
        ("c1_all", "every subject has a competent level", not n["c1_fail"]),
        ("c1_art58_alone", "no listed item rests on art58 alone", not [a for a in n["c1_residual_only"] if a[0] in data.items]),
        ("c1_art58_unlisted", "a subject no list names rests on art58 alone", ("probe_unlisted",) in n["c1_residual_only"]),
        ("c2_premise_nonempty", "there are ontology edges", bool(n["edge"]) or bool(data.edge)),
        ("c2_refuted", f"C2 witnesses (edges between two exclusive lists) {len(c2)}, Lean 95", len(c2) == 95),
        ("c2_by_kind", "C2 witnesses by kind same/broader/overlaps = Lean [13, 8, 74]",
         [sum(1 for a in c2 if a[1] == k) for k in ("same", "broader", "overlaps")] == [13, 8, 74]),
        ("c2_by_conf", "C2 witnesses by confidence high/medium/low = Lean [41, 31, 23]",
         [sum(1 for a in c2 if a[4] == k) for k in ("high", "medium", "low")] == [41, 31, 23]),
        ("c3_premise", f"LGOA s11 functions {len(n['function'])}, Lean 297", len(n["function"]) == 297),
        ("c3_refuted_narrow", f"C3 witnesses, narrow {len(unc(n))}, Lean 31", len(unc(n)) == 31),
        ("c3_refuted_broad", f"C3 witnesses, broad {len(unc(b))}, Lean 23", len(unc(b)) == 23),
        ("c3_both", "broad witnesses all narrow ones (23); readers A and B agree on 21",
         len(unc(n) & unc(b)) == 23 and len(wit["reader_a"] & wit["reader_b"]) == 21),
        ("c3_items_in_8_9", "every heading item is in Sch8 or Sch9", not n["bad_heading_item"]),
        ("c4_premise", "concurrent items 40", len({a[1] for a in n["grant"] if a[2] == "concurrent"}) == 40),
        ("c4_proved", "every pair of holders of a concurrent item has a priority rule", not n["c4_fail"]),
        ("c4_excl_excl_gap", f"no rule on any of the {len(pairs)} C2 pairs (C-excl-excl = gap)",
         {(a[0], a[1]) for a in n["c4_no_rule_excl_excl"]} == pairs),
    ]
    return [(LEAN_C + t, what, ok) for t, what, ok in C]


def cross_check(P: dict, data: Data, lean_theorems: list[str]) -> dict:
    claims = lean_claims(P, data)
    named = {t for t, _, _ in claims}
    lean_c = {t for t in lean_theorems if t.startswith(LEAN_C)}
    return {"claims": len(claims), "agree": sum(ok for _, _, ok in claims),
            "disagree": [{"theorem": t, "check": w} for t, w, ok in claims if not ok],
            "no_claim": sorted(lean_c - named), "no_theorem": sorted(named - lean_c)}


def run(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.rulesolve clingo", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rules", type=Path, default=RULES_C, help="slice C rules directory (default: data/rules/np/c)")
    ap.add_argument("--priority", type=Path, default=PRIORITY, help="priority rules in force (default: asp/priority.lp)")
    ap.add_argument("--cases", type=Path, nargs="*", help="JSON-lines C case files (default: every signed C case)")
    ap.add_argument("--answers", type=Path, help="write the answers here as JSON lines")
    ap.add_argument("--summary", type=Path, help="write the JSON summary here as well as to stdout")
    ap.add_argument("--no-lean", action="store_true", help="skip the comparison with the Lean backend")
    ap.add_argument("--no-build", action="store_true", help="use the Lean executable as last built")
    ap.add_argument("--log", type=Path, default=LOG, help=f"timestamped log file (default: {LOG.relative_to(ROOT)})")
    a = ap.parse_args(argv)
    t0 = time.perf_counter()
    a.log.parent.mkdir(parents=True, exist_ok=True)
    z3_common.LOG_FILE = a.log
    log(f"log file: {a.log}")

    from app.rulesolve import lean_backend as lean
    from app.rulesolve.z3_check import _same
    try:
        data = Data(a.rules)
    except ValueError as exc:
        print(f"bad rules: {exc}", file=sys.stderr)
        return 2
    official = a.rules.resolve() == RULES_C.resolve() and a.priority.resolve() == PRIORITY.resolve()
    try:
        cases = lean.load_cases(C_FILES) if not a.cases else [
            (None, json.loads(line)) for p in a.cases for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
        log(f"answering {sum(len(c.get('expected') or c.get('readings', [{}])) for _, c in cases)} entries")
        ans = answers(cases, data, a.priority)
    except (ValueError, KeyError) as exc:
        print(f"bad case: {exc}", file=sys.stderr)
        return 2
    log(f"answered {len(ans)}: {sum(x.get('correct') is True for x in ans)} correct, {sum(x.get('correct') is False for x in ans)} wrong")

    P = properties(data, a.priority)
    confl = conflicts(P["narrow"], data)
    cc = cross_check(P, data, lean.theorems()) if official else None
    log(f"C1-C4: {len(confl)} unprioritised conflicts; Lean theorems "
        + (f"{cc['agree']}/{cc['claims']} agree" if cc else "not compared (other rules or priority)"))

    disagree, compared = [], 0
    if not a.no_lean and official:
        if not a.no_build:
            lean.build()
        for x, z in zip(lean.answer(cases=cases), ans):
            assert x.case["id"] == z["id"] and x.entry["readings"] == z["readings"]
            compared += 1
            if not _same(x.outcome, z["outcome"]):
                disagree.append({"id": z["id"], "readings": z["readings"], "lean": x.outcome, "clingo": z["outcome"]})
        log(f"Lean answered {compared}; {len(disagree)} differ")

    if a.answers:
        with a.answers.open("w", encoding="utf-8") as fh:
            for z in ans:
                fh.write(json.dumps({k: v for k, v in z.items() if k != "expected"}, ensure_ascii=False) + "\n")
    wrong = [{"id": z["id"], "readings": z["readings"], "expected": z["expected"], "got": z["outcome"]}
             for z in ans if z.get("correct") is False]
    conc = [c for c in confl if "edge_rule" not in c]
    summary = {
        "rules": str(a.rules), "priority": str(a.priority),
        "cases": {"answered": len(ans), "compared": sum("correct" in z for z in ans),
                  "correct": sum(z.get("correct") is True for z in ans), "wrong": wrong},
        "lean": None if a.no_lean or not official else {"compared": compared, "disagree": disagree},
        "properties": {"C2_witness_edges": len(P["narrow"]["c2_fail"]),
                       "C3_uncovered": {"narrow": sorted(x[0] for x in P["narrow"]["c3_fail"]),
                                        "broad": sorted(x[0] for x in P["broad"]["c3_fail"])},
                       "C4_failures": sorted(P["narrow"]["c4_fail"]), "lean_cross_check": cc},
        "unprioritised_conflicts": {"concurrent": conc, "exclusive_lists": [c for c in confl if "edge_rule" in c]},
        "time_s": round(time.perf_counter() - t0, 1),
    }
    text = json.dumps(summary, indent=1, ensure_ascii=False)
    if a.summary:
        a.summary.write_text(text + "\n", encoding="utf-8")
    print(text)
    bad = wrong or disagree or conc or (cc and (cc["disagree"] or cc["no_claim"] or cc["no_theorem"]))
    log(f"done in {summary['time_s']}s")
    return 1 if bad else 0
