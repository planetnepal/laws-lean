#!/usr/bin/env python3
"""One-time conversion: the signed method-pilot reference into `.rule` facts under data/rules/np/.

Design: docs/decisions/2026-12-16-lean-backend-design.md, section 3.2. After this run the `.rule`
files are the source; `app/rulesolve/lean_gen.py` turns them into LawsLean/C/Data.lean.

Reads matters.json, interpretation.md section 3 (via the arm packet, which holds the same text) and
signoffs.toml, and quotes each clause's Nepali text from the local corpus (git-ignored), so it needs
the corpus. Status: `formal` where the reference is signed, `llm-suggested` where the point is held for counsel
or one reader alone holds it (C3-breadth).

Also F1 (IGFA shares, data/rules/np/f1/) and F2 (Income Tax Act Schedule 1 band tables, both fiscal
years, data/rules/np/f2/).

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
OUT = ROOT / "data/rules/np"
CORPUS = {
    "constitution": (ROOT / "data/corpus/np/constitution/constitution-of-nepal-2072/ne.jsonl", "2020-06-18",
                     "Constitution of Nepal, Nepali text as amended to 2077-03-04 BS (2020-06-18)"),
    "lgoa": (ROOT / "data/corpus/np/acts/local-government-operation-act-2074/ne.jsonl", "2025-04-01",
             "Local Government Operation Act 2074, Nepali text as amended to 2081-12-18 BS (about 2025-04-01)"),
}
LEVEL = {"federation": "federation", "province": "province", "local": "local"}
# F1 and F2 clause text: the packets' clause files, which build_packet.py copies byte for byte from the
# corpus. Versions: the date the text is amended to (IGFA 2075-11-19 BS), or the first day of the
# fiscal year a Finance Act schedule applies to (Shrawan 1).
FDOCS = {"igfa": ("np-igfa-2074", "2019-03-03"),
         "ita-fy2082-83": ("np-income-tax-act-2058", "2025-07-17"),
         "ita-fy2083-84": ("np-income-tax-act-2058", "2026-07-17")}
FCLAUSES = {"igfa": PACKET / "clauses/F1-igfa.ne.jsonl",
            "ita-fy2082-83": PACKET / "clauses/F2-ita-sch1.fy2082-83.ne.jsonl",
            "ita-fy2083-84": PACKET.parent / "packet-fy2083-84/clauses/F2-ita-sch1.fy2083-84.ne.jsonl"}

# F1: the shares each provision states, in the order the Act names the recipients (percent), and who
# holds the money. Transcribed from interpretation.md section 4 (signed F1 entries).
F1 = [("s5.2", "s5_2", "IGFA s5(2): the collecting municipality deposits 60% locally and 40% to the province",
       [("province", 40), ("local", 60)], "local"),
      ("s6.2", "s6_2", "IGFA s6(2): federal divisible fund, 70% federation, 15% provinces, 15% local levels",
       [("federation", 70), ("province", 15), ("local", 15)], "federation"),
      ("s6a.2", "s6a_2", "IGFA s6A(2): provincial divisible fund (vehicle tax), 60% province, 40% local levels",
       [("province", 60), ("local", 40)], "province"),
      ("s7.2", "s7_2", "IGFA s7(2) with Schedule 4 rows 1-5: royalties, 50% federation, 25% province, 25% local",
       [("federation", 50), ("province", 25), ("local", 25)], "federation")]

# F2: Schedule 1 s1 band tables (rupees, percent), from interpretation.md section 5 (signed F2 entries).
# Per clause: (clause, facts). band_to = upper edge of the band; fixed = the fixed amount stated at the
# band's lower edge; from_band_a = the part of the fixed amounts that is "as per clause (a)";
# surcharge_above / surcharge_rate = clause (e), with the rate under each F2-surcharge reading.
def _f2(fy, sch, t):
    a, b, c, d = t["bands"]
    out = {f"{sch}.a": [("band_to", "a", a[0]), ("rate", "a", a[1])],
           f"{sch}.b": [("band_to", "b", b[0]), ("rate", "b", b[1]), ("fixed", "b", b[2]), ("from_band_a", t["a_part"])],
           f"{sch}.c": [("band_to", "c", c[0]), ("rate", "c", c[1]), ("fixed", "c", c[2])],
           f"{sch}.d": ([("band_to", "d", d[0])] if d[0] else []) + [("rate", "d", d[1]), ("fixed", "d", d[2])],
           f"{sch}.e": []}
    for tier, (above, pct, pp) in t["surcharge"].items():
        out[f"{sch}.e"] += [("surcharge_above", tier, above), ("surcharge_rate", tier, "pct_of_rate", pct),
                            ("surcharge_rate", tier, "percentage_points", pp)]
    return out


F2 = {("ita-fy2082-83", "fy2082_83", "individual", "sch1.1.1"): {
          "bands": [(500000, 1, None), (700000, 10, 5000), (1000000, 20, 25000), (2000000, 30, 85000)],
          "a_part": 5000, "surcharge": {"tier1": (2000000, 36, 50), "tier2": (5000000, 39, 60)}},
      ("ita-fy2082-83", "fy2082_83", "couple", "sch1.1.2"): {
          "bands": [(600000, 1, None), (800000, 10, 6000), (1100000, 20, 26000), (2000000, 30, 86000)],
          "a_part": 6000, "surcharge": {"tier1": (2000000, 36, 50), "tier2": (5000000, 39, 60)}},
      ("ita-fy2083-84", "fy2083_84", "individual", "sch1.1.1"): {
          "bands": [(1000000, 1, None), (1500000, 10, 10000), (2500000, 20, 60000), (None, 27, 260000)],
          "a_part": 10000, "surcharge": {"tier1": (4000000, 29, 29)}}}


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
    if doc in FDOCS:
        document, version = FDOCS[doc]
    else:
        document, version = ("constitution" if doc == "constitution" else "local-government-operation-act-2074",
                             CORPUS[doc][1])
    text = text_by_id[clause]["text"]
    h = {"schema": "laws-lean/rule@0", "id": rid, "title": title, "encoding": "deontic", "status": status,
         "priority": 100}
    if kind:
        h["kind"] = kind
    if notes:
        h["notes"] = notes
    h["source"] = {"corpus": "np", "document": document, "version": version, "clause": clause,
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
        files[f"c/schedules/{n['id'].replace('.', '-')}.rule"] = RuleFile(h, rules)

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
        files[f"c/ontology/{e['id']}.rule"] = RuleFile(h, [fact(f"{e['id']}_{e['kind']}", e["kind"], item(e["from"]),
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
        files[f"c/lgoa/{hd.replace('.', '-')}.rule"] = RuleFile(header(
            f"np.lgoa.{hd}", f"LGOA {hd}: functions and the schedule items they name",
            "lgoa", hd, lg, "formal", sign, kind="competence",
            notes="Leaves, the schedule items both readers name, and the leaves both readers found uncovered "
                  "(signoffs.toml C2 and matters:lgoa_uncovered)."), both)
        if disputed:
            files[f"c/lgoa/{hd.replace('.', '-')}.c3-breadth.rule"] = RuleFile(header(
                f"np.lgoa.{hd}.c3-breadth", f"LGOA {hd}: points one reader alone holds (C3-breadth)",
                "lgoa", hd, lg, "llm-suggested", None, kind="competence",
                notes="Held for counsel (C3-breadth, laws-lean-dh0.7.9.4): the schedule items or uncovered "
                      "leaves only one reader found. Lean keeps them as the narrow and broad readings."), disputed)
    build_f(files, so)
    return files


def build_f(files, so):
    texts = {k: {r["id"]: r for r in map(json.loads, v.read_text(encoding="utf-8").splitlines())}
             for k, v in FCLAUSES.items()}
    for clause, name, title, shares, holder in F1:
        rules = [fact(f"{name}_share_{lv}", "share", Const(name), Const(lv), Const(str(n))) for lv, n in shares]
        rules.append(fact(f"{name}_holder", "holder", Const(name), Const(holder)))
        files[f"f1/{clause.replace('.', '-')}.rule"] = RuleFile(header(
            f"np.igfa.{clause}", title, "igfa", clause, texts["igfa"], "formal", so[f"F1:{clause}"],
            kind="definition"), rules)
    for (doc, fy, sch_name, sch), table in F2.items():
        for clause, fs in _f2(fy, sch, table).items():
            rules = []
            for f in fs:
                pred, args = f[0], f[1:]
                label = "_".join([fy, sch_name, pred] + [str(a) for a in args[:-1]])
                rules.append(fact(label, pred, Const(fy), Const(sch_name), *(Const(str(a)) for a in args)))
            fyd = fy.replace("_", "-")
            files[f"f2/{fyd}/{clause.replace('.', '-')}.rule"] = RuleFile(header(
                f"np.ita.{fyd}.{clause}", f"Income Tax Act Schedule 1, {clause}, FY {fyd.replace('fy', '').replace('-', '/')}",
                doc, clause, texts[doc], "formal", so[f"F2:{fyd}:{clause}"], kind="definition"), rules)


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
