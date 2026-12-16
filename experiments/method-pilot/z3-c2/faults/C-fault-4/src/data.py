"""Slice C source data for the second Z3 encoder (z3-c2).

Everything here is read from the packet (experiments/method-pilot/arms/packet):
  - matters.json           : the signed matter ontology (118 schedule items, edges)
  - interpretation.md §3   : the signed LGOA s11 readings (schedule items and uncovered
                             leaves per heading, for reader A and reader B)
  - clauses/C-lgoa-s11.ne.jsonl : the pinned LGOA s11 clause IDs (to enumerate functions)

The "law" edits used by phase-2 faults live in the three dicts/lists at the top, so a fault
copy re-encodes the edited provision by changing them (and nothing else in this file).
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
def _pilot_dir(d):
    while os.path.basename(d) != "method-pilot":
        d = os.path.dirname(d)
    return d


PACKET = os.path.join(_pilot_dir(HERE), "arms", "packet")

# --- Source-text edits (empty in the frozen encoding) -----------------------------------
# Constitution Schedules 5-9: item -> schedule it is listed in. Default: the item id prefix.
SCHEDULE_OVERRIDES = {}          # e.g. {"sch5.22": "sch6"}
# Ontology edges added by an edit: (kind, from_item, to_item, id)
EXTRA_EDGES = [("overlaps", "sch5.25", "sch6.21", "fault4")]  # C-fault-4: added overlaps edge
# Provisions present in the text (art57.x, art58, sch5.35 restating it).
PROVISIONS = {
    "art57.1": True, "art57.2": True, "art57.3": True, "art57.4": True, "art57.5": True,
    "art57.6": True, "art57.7": True, "art58": True, "sch5.35": True,
}
# -----------------------------------------------------------------------------------------

LEVELS = ["federation", "province", "local"]
SCHEDS = ["sch5", "sch6", "sch7", "sch8", "sch9"]


def load_matters():
    with open(os.path.join(PACKET, "matters.json")) as f:
        return json.load(f)


def items_and_schedules():
    """Return (ordered item ids, {item: schedule}) after source edits."""
    m = load_matters()
    ids = [n["id"] for n in m["nodes"]]
    sched = {i: i.split(".")[0] for i in ids}
    sched.update(SCHEDULE_OVERRIDES)
    if not PROVISIONS["sch5.35"]:
        ids = [i for i in ids if i != "sch5.35"]
        sched.pop("sch5.35", None)
    return ids, sched


def edges():
    """Item-level projection of the ontology edges: list of (id, kind, from_item, to_item, confidence)."""
    m = load_matters()
    out = []
    for e in m["edges"]:
        out.append((e["id"], e["kind"], e["from"].split("#")[0], e["to"].split("#")[0],
                    e.get("confidence", "")))
    for (kind, a, b, eid) in EXTRA_EDGES:
        out.append((eid, kind, a, b, "fault"))
    return out


# --- LGOA s11 --------------------------------------------------------------------------------
NON_FUNCTION_CLAUSES = {"s11.1", "s11.3", "s11.6", "s11.7", "s11.8"}  # declaratory/procedural


def s11_functions():
    """Terminal clauses of s11(2), s11(4), s11(5) = the LGOA functions (C3 universe)."""
    rows = [json.loads(l) for l in open(os.path.join(PACKET, "clauses", "C-lgoa-s11.ne.jsonl"))]
    ids = [r["id"] for r in rows]
    leaves = [i for i in ids if not any(j.startswith(i + ".") for j in ids)]
    return [l for l in leaves if l not in NON_FUNCTION_CLAUSES]


def heading_of(fn):
    return ".".join(fn.split(".")[:3])


def _json_after(label, block):
    m = re.search(re.escape(label) + r" = `(\[.*?\])`", block)
    return json.loads(m.group(1)) if m else None


def s11_table():
    """Per heading (s11.2.a ... s11.5.d): items and uncovered leaves under readers A and B.

    Reader A's view = the adopted 'Decisions' line; reader B's = the 'Schedule items: ... B'
    and 'B uncovered leaves' lines where present. A missing B line means B agrees with A on
    items, and B lists no uncovered leaf for that heading (checked against the dispute
    C3-breadth witness lists in props.py).
    """
    text = open(os.path.join(PACKET, "interpretation.md"), encoding="utf-8").read()
    sec = text.split("## 3. C — Local Government Operation Act 2074, s11")[1].split("## 4.")[0]
    blocks = re.split(r"\n### ", sec)
    table = {}
    for b in blocks[1:]:
        hid = b.split("\n", 1)[0].strip()
        if not re.fullmatch(r"s11\.[245]\.[a-z]", hid):
            continue
        dec = b.split("- Decisions:", 1)[1].split("\n", 1)[0]
        items_a = _json_after("schedule_items", dec)
        unc_a = [x["leaf"] for x in (_json_after("uncovered_leaves", dec) or [])]
        sline = re.search(r"- Schedule items: A = `(\[.*?\])`; B = `(\[.*?\])`", b)
        items_b = json.loads(sline.group(2)) if sline else list(items_a)
        if sline:
            assert json.loads(sline.group(1)) == items_a, hid
        bl = re.search(r"- B uncovered leaves: `(\[.*?\])`\n", b)
        unc_b = [x["leaf"] for x in json.loads(bl.group(1))] if bl else []
        table[hid] = {"narrow": {"items": items_a, "uncovered": unc_a},
                      "broad": {"items": items_b, "uncovered": unc_b}}
    return table


# Functions listed under both s11(2) and s11(4) (dispute C2-dup clause list, interpretation §1).
C2_DUP_PAIRS = [("s11.2.s.2", "s11.4.c.2"), ("s11.2.s.5", "s11.4.c.1"), ("s11.2.k.3", "s11.4.c.3"),
                ("s11.2.f.3", "s11.4.g.1"), ("s11.2.v.2", "s11.4.h"), ("s11.2.j.13", "s11.4.e.23")]
