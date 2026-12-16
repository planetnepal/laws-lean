#!/usr/bin/env python3
"""One-time conversion: the signed slice C reference into `.rule` facts under data/rules/np/c/.

Design: docs/decisions/2026-12-16-lean-backend-design.md, section 3.2. After this run the `.rule`
files are the source; `app/rulesolve/lean_gen.py` turns them into LawsLean/C/Data.lean.

Reads matters.json, interpretation.md section 3 (via the arm packet, which holds the same text) and
signoffs.toml, and quotes each clause's Nepali text from the local corpus (git-ignored), so it needs
the corpus. Status: `formal` where the reference is signed, `llm-suggested` where the point is held for counsel
or one reader alone holds it (C3-breadth).

Usage: python3 -I experiments/method-pilot/reference/to_rules.py [--check]
"""

import json
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from app.rulespec.model import Atom, Compound, Const, Rule, RuleFile  # noqa: E402
from app.rulespec.parser import dump  # noqa: E402

REF = ROOT / "experiments/method-pilot/reference"
PACKET = ROOT / "experiments/method-pilot/arms/packet"
OUT = ROOT / "data/rules/np/c"
CORPUS = {
    "constitution": (ROOT / "data/corpus/np/constitution/constitution-of-nepal-2072/ne.jsonl", "2020-06-18",
                     "Constitution of Nepal, Nepali text as amended to 2077-03-04 BS (2020-06-18)"),
    "lgoa": (ROOT / "data/corpus/np/acts/local-government-operation-act-2074/ne.jsonl", "2025-04-01",
             "Local Government Operation Act 2074, Nepali text as amended to 2081-12-18 BS (about 2025-04-01)"),
}
LEVEL = {"federation": "federation", "province": "province", "local": "local"}


def clauses(doc):
    return {r["id"]: r for r in map(json.loads, CORPUS[doc][0].read_text(encoding="utf-8").splitlines())}


def signoffs():
    return {s["id"]: s for s in tomllib.loads((REF / "signoffs.toml").read_text(encoding="utf-8"))["signoff"]}


def item(i):
    s, n = i.split("#")[0].replace("sch", "").split(".")
    return Compound("item", (Const(str(int(s))), Const(str(int(n)))))


def sym(clause_id):
    return clause_id.replace(".", "_")


def fact(label, pred, *args):
    return Rule(label=label, head=Atom(pred, tuple(args)))


def header(rid, title, doc, clause, text_by_id, status, sign, notes=None, kind=None):
    text = text_by_id[clause]["text"]
    h = {"schema": "laws-lean/rule@0", "id": rid, "title": title, "encoding": "deontic", "status": status,
         "priority": 100}
    if kind:
        h["kind"] = kind
    if notes:
        h["notes"] = notes
    h["source"] = {"corpus": "np", "document": "constitution" if doc == "constitution" else
                   "local-government-operation-act-2074", "version": CORPUS[doc][1], "clause": clause,
                   "span": [0, len(text)], "text": text, "language": "ne", "verified": True}
    # the reference was drafted by agent readers and signed by a human; unsigned points stay llm-suggested
    h["provenance"] = {"author": "llm", "model": "claude-opus-5-5", "date": "2026-12-16"}
    if sign:
        h["signoff"] = {"by": sign["by"], "date": sign["on"].isoformat(), "note": f"signoffs.toml {sign['id']}"}
    return h


def edge_group(e, nodes):
    kinds = {nodes[x.split("#")[0]]["list_kind"] for x in (e["from"], e["to"])}
    if e["kind"] != "overlaps":
        g = "other"
    elif kinds == {"exclusive"}:
        g = "exclusive–exclusive"
    elif kinds == {"exclusive", "concurrent"}:
        g = "exclusive–concurrent"
    else:
        g = "other"
    return f"matters:{g}:{e['confidence']}"


def build():
    m = json.loads((PACKET / "matters.json").read_text(encoding="utf-8"))
    interp = (PACKET / "interpretation.md").read_text(encoding="utf-8")
    so = signoffs()
    con, lg = clauses("constitution"), clauses("lgoa")
    files = {}
    nodes = {n["id"]: n for n in m["nodes"]}

    # 1. schedule items: one file per item
    for n in m["nodes"]:
        s, k = n["id"].replace("sch", "").split(".")
        rules = [fact(f"{sym(n['id'])}_{LEVEL[lv]}", "listed", item(n["id"]), Const(LEVEL[lv])) for lv in n["levels"]]
        h = header(f"np.constitution.{n['id']}", f"Schedule {s}, item {k}: {n['label_en']}", "constitution",
                   n["id"], con, "formal", so["matters:nodes"], kind="competence")
        files[f"schedules/{n['id'].replace('.', '-')}.rule"] = RuleFile(h, rules)

    # 2. ontology edges: one file per edge; held edges stay llm-suggested
    for e in m["edges"]:
        grp = edge_group(e, nodes)
        sign = so[grp]
        held = e["id"] in sign.get("held_edges", [])
        conf = e["confidence"]
        note = (f"{e['kind']} {e['from']} -> {e['to']} ({conf}). {e['rationale']}"
                + (" Held for counsel; see signoffs.toml." if held else ""))
        h = header(f"np.ontology.{e['id']}", f"Matter ontology edge {e['id']}: {e['from']} {e['kind']} {e['to']}",
                   "constitution", e["from"].split("#")[0], con, "llm-suggested" if held else "formal",
                   None if held else sign, notes=note, kind="definition")
        files[f"ontology/{e['id']}.rule"] = RuleFile(h, [fact(f"{e['id']}_{e['kind']}", e["kind"], item(e["from"]),
                                                              item(e["to"]), Const(conf))])

    # 3. LGOA s11 headings, their leaves, schedule items per reader, uncovered leaves per reader
    par = {c["id"]: c["parent"] for c in map(json.loads, (PACKET / "clauses/C-lgoa-s11.ne.jsonl").read_text(
        encoding="utf-8").splitlines())}
    haschild = {p for p in par.values() if p}
    leaves = [c for c in par if c not in haschild and len(c.split(".")) >= 3 and c.split(".")[1] in ("2", "4", "5")]
    head_of = lambda x: ".".join(x.split(".")[:3])  # noqa: E731
    headings = sorted({head_of(x) for x in leaves}, key=lambda h: [int(p) if p.isdigit() else p for p in h.split(".")])
    secs = {s.split("\n", 1)[0].strip(): s for s in re.split(r"\n### ", interp)}
    A, B = set(), set()
    for name, s in secs.items():
        if name.startswith("s11"):
            for mm in re.finditer(r"- Decisions:.*?uncovered_leaves = `(\[.*?\])`", s):
                A |= {d["leaf"] for d in json.loads(mm.group(1))}
            for mm in re.finditer(r"- B uncovered leaves: `(\[.*?\])`", s):
                B |= {d["leaf"] for d in json.loads(mm.group(1))}
    for hd in headings:
        s = secs[hd]
        mA = re.search(r"- Schedule items: A = `(\[.*?\])`; B = `(\[.*?\])`", s)
        if mA:
            ia, ib = json.loads(mA.group(1)), json.loads(mA.group(2))
        else:
            ia = ib = json.loads(re.search(r"schedule_items = `(\[.*?\])`", s).group(1))
        mine = [x for x in leaves if head_of(x) == hd]
        both = [fact(f"{sym(hd)}_names_{sym(i)}", "names", Const(sym(hd)), item(i)) for i in ia if i in ib]
        both += [fact(f"{sym(x)}_function", "function", Const(sym(x)), Const(sym(hd))) for x in mine]
        both += [fact(f"{sym(x)}_uncovered", "uncovered", Const(sym(x))) for x in mine if x in A and x in B]
        disputed = [fact(f"{sym(hd)}_names_{sym(i)}_reader_a", "names_reader_a", Const(sym(hd)), item(i))
                    for i in ia if i not in ib]
        disputed += [fact(f"{sym(hd)}_names_{sym(i)}_reader_b", "names_reader_b", Const(sym(hd)), item(i))
                     for i in ib if i not in ia]
        disputed += [fact(f"{sym(x)}_uncovered_reader_a", "uncovered_reader_a", Const(sym(x)))
                      for x in mine if x in A and x not in B]
        disputed += [fact(f"{sym(x)}_uncovered_reader_b", "uncovered_reader_b", Const(sym(x)))
                      for x in mine if x in B and x not in A]
        sign = so.get(f"C2:{hd}")
        files[f"lgoa/{hd.replace('.', '-')}.rule"] = RuleFile(header(
            f"np.lgoa.{hd}", f"LGOA {hd}: functions and the schedule items they name",
            "lgoa", hd, lg, "formal", sign, kind="competence",
            notes="Leaves, the schedule items both readers name, and the leaves both readers found uncovered "
                  "(signoffs.toml C2 and matters:lgoa_uncovered)."), both)
        if disputed:
            files[f"lgoa/{hd.replace('.', '-')}.c3-breadth.rule"] = RuleFile(header(
                f"np.lgoa.{hd}.c3-breadth", f"LGOA {hd}: points one reader alone holds (C3-breadth)",
                "lgoa", hd, lg, "llm-suggested", None, kind="competence",
                notes="Held for counsel (C3-breadth, laws-lean-dh0.7.9.4): the schedule items or uncovered "
                      "leaves only one reader found. Lean keeps them as the narrow and broad readings."), disputed)
    return files


def main():
    check = "--check" in sys.argv
    files = build()
    stale = []
    for rel, rf in files.items():
        p = OUT / rel
        text = dump(rf)
        if check:
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                stale.append(rel)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
    if check:
        print("up to date" if not stale else f"{len(stale)} stale, e.g. {stale[:3]}")
        return 1 if stale else 0
    print(f"wrote {len(files)} files under {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
