"""C: competence allocation (Constitution arts 57-58, Schedules 5-9; LGOA s11) as Z3 constraints.

Encoded from interpretation.md sections 1-3 and matters.json (the signed-off matter ontology, read
as data). Matters are the 118 schedule items plus one element UNLISTED standing for any subject
that no list names. Levels: federation, province, local.

Readings (switches):
  C-excl         A (signed) | B
  C-residual     R1 (signed)
  C-excl-excl    gap (signed) | general-paramountcy | scale-partition
  C-excl-conc    concurrent-operates (signed)
  C2-dup         by-constitutional-matter (recommended) | local-scale-exclusive | concurrent-prevails  [pending]
  C2-s11.7       read-down (recommended) | delegated-legislation | invalid-pro-tanto                    [pending]
  C3-breadth     narrow (recommended) | broad                                                         [pending]
Every predicate is defined by tracked ground rules (iff), so its value in any model is forced and
an unsat core names clause IDs and ontology edge IDs.
"""
from __future__ import annotations

import json
from itertools import product

import z3

from common import PACKET, TrackedSolver

DEFAULT_READINGS = {"C-excl": "A", "C-residual": "R1", "C-excl-excl": "gap",
                    "C-excl-conc": "concurrent-operates", "C2-dup": "by-constitutional-matter",
                    "C2-s11.7": "read-down", "C3-breadth": "narrow",
                    "C2-s11.4-subject-to": "paramountcy"}
PENDING = ["C2-dup", "C2-s11.7", "C3-breadth"]
ALTERNATIVES = {"C2-dup": ["by-constitutional-matter", "local-scale-exclusive", "concurrent-prevails"],
                "C2-s11.7": ["read-down", "delegated-legislation", "invalid-pro-tanto"],
                "C3-breadth": ["narrow", "broad"]}

LEVELS = ["federation", "province", "local"]
LISTS = ["sch5", "sch6", "sch7", "sch8", "sch9"]
# art57.1-57.5 and the schedule headers: which levels each list grants, and its kind.
LIST_GRANTS = {
    "sch5": (["federation"], "exclusive", "art57.1"),
    "sch6": (["province"], "exclusive", "art57.2"),
    "sch7": (["federation", "province"], "concurrent", "art57.3"),
    "sch8": (["local"], "exclusive", "art57.4"),
    "sch9": (["federation", "province", "local"], "concurrent", "art57.5"),
}
# art57.6: on sch7/sch9 matters federal law prevails over provincial and local law.
# art57.7: on sch9 matters provincial law prevails over local law.
PRIORITY_RULES = [
    ("art57.6", ["sch7", "sch9"], "federation", ["province", "local"]),
    ("art57.7", ["sch9"], "province", ["local"]),
]
RESIDUAL_RULES = ["art58", "sch5.35"]   # C-residual = R1: one default stated twice

# C3: reader decisions on uncovered LGOA functions (interpretation.md section 3, the
# `uncovered_leaves` of each s11 entry = reader A, and "B uncovered leaves" = reader B).
# Filled from interpretation.md at load time (see load_c3_witnesses).


def load_ontology():
    with open(PACKET / "matters.json", encoding="utf-8") as f:
        return json.load(f)


def load_c3_witnesses():
    import re
    txt = (PACKET / "interpretation.md").read_text(encoding="utf-8")
    A, B = set(), set()
    for mm in re.finditer(r"uncovered_leaves = `(\[.*?\])`", txt):
        A |= {x["leaf"] for x in json.loads(mm.group(1))}
    for mm in re.finditer(r"- B uncovered leaves: `(\[.*?\])`", txt):
        B |= {x["leaf"] for x in json.loads(mm.group(1))}
    return A, B


def load_heading_items():
    """Per LGOA s11 heading, the Schedule items each reader links it to (interpretation.md s3):
    the adopted `schedule_items` decision (reader A) and, where they differ, reader B's list."""
    import re
    txt = (PACKET / "interpretation.md").read_text(encoding="utf-8")
    out = {}
    for sec in re.split(r"\n### ", txt):
        head = sec.split("\n", 1)[0].strip()
        if not head.startswith("s11"):
            continue
        a = re.search(r"schedule_items = `(\[.*?\])`", sec)
        b = re.search(r"Schedule items: A = `(\[.*?\])`; B = `(\[.*?\])`", sec)
        items_a = json.loads(a.group(1)) if a else []
        items_b = json.loads(b.group(2)) if b else items_a
        if b:
            items_a = json.loads(b.group(1))
        out[head] = {"narrow": items_a, "broad": items_b}
    return out


def load_functions():
    rows = []
    with open(PACKET / "clauses/C-lgoa-s11.ne.jsonl", encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
    parent = {r["id"]: r.get("parent") for r in rows}
    has_child = {r.get("parent") for r in rows}
    # functions = terminal provisions below a lettered heading (s11.1/.3/.6/.7/.8 are whole subsections)
    funcs = [r["id"] for r in rows if r["id"] not in has_child and r["level"] != "clause"]

    def heading(fid):
        cur = fid
        while parent.get(cur) and parent[cur] not in ("s11.2", "s11.4", "s11.5", "s11"):
            cur = parent[cur]
        return cur
    return funcs, {f: heading(f) for f in funcs}


_N = [0]


def fresh(name):
    """Z3 declares enumeration sorts globally; give each model its own sort names."""
    _N[0] += 1
    return f"{name}{_N[0]}"


class CModel:
    def __init__(self, readings: dict | None = None, ontology: dict | None = None,
                 drop_rules: set | None = None, edits: dict | None = None):
        """edits/drop_rules exist only for seeded-fault copies; the frozen arm passes neither."""
        self.r = {**DEFAULT_READINGS, **(readings or {})}
        self.ont = ontology or load_ontology()
        self.drop = set(drop_rules or ())
        self.edits = edits or {"add_edges": [{"id": "fault4", "kind": "overlaps", "from": "sch5.25", "to": "sch6.21"}]}  # FAULT: added ontology edge
        nodes = self.ont["nodes"]
        self.items = [n["id"] for n in nodes] + ["UNLISTED"]
        self.node = {n["id"]: n for n in nodes}
        self.schedule_of = {n["id"]: n["schedule"] for n in nodes}
        self.schedule_of.update(self.edits.get("schedule_of", {}))
        for gone in self.edits.get("delete_items", []):
            self.items.remove(gone)
            self.schedule_of.pop(gone, None)
        self.Item, item_consts = z3.EnumSort(fresh("Item"), self.items)
        self.I = dict(zip(self.items, item_consts))
        self.Level, lv = z3.EnumSort(fresh("Level"), LEVELS)
        self.L = dict(zip(LEVELS, lv))
        self.List, ls = z3.EnumSort(fresh("List"), LISTS)
        self.S = dict(zip(LISTS, ls))
        self.inlist = z3.Function("inlist", self.Item, self.List, z3.BoolSort())
        self.grants = z3.Function("grants", self.Level, self.Item, z3.BoolSort())
        self.residual = z3.Function("residual", self.Item, z3.BoolSort())
        self.power = z3.Function("power", self.Level, self.Item, z3.BoolSort())
        self.exclusive = z3.Function("exclusive", self.List, z3.BoolSort())
        self.prevails = z3.Function("prevails", self.Level, self.Level, self.Item, z3.BoolSort())
        self.overlaps = z3.Function("overlaps", self.Item, self.Item, z3.BoolSort())
        self.ts = TrackedSolver()
        self._build()

    def rule(self, cid, f):
        if cid not in self.drop:
            self.ts.rule(cid, f)

    # ------------------------------------------------------------------------------------------
    def _build(self):
        R, I, L, S = self.rule, self.I, self.L, self.S
        # Schedules 5-9: which list each item is in (sch5..sch9 headers; items from matters.json)
        for m in self.items:
            for lst in LISTS:
                R(lst, self.inlist(I[m], S[lst]) == z3.BoolVal(self.schedule_of.get(m) == lst))
        # Kind of each list (art57.1-57.5 decisions: list_kind)
        for lst, (_, kind, art) in LIST_GRANTS.items():
            R(art, self.exclusive(S[lst]) == z3.BoolVal(kind == "exclusive"))
        # art57.1-57.5: a list grants power over its items to the levels it names.
        # C-excl = A: the grants are closed (arts 109, 197, 221(2), 226(1)): no other level holds
        # the power through that list. The closure is the "only if" half below.
        for lv, m in product(LEVELS, self.items):
            sources = [(lst, art) for lst, (lvls, _, art) in LIST_GRANTS.items() if lv in lvls]
            for lst, art in sources:
                R(art, z3.Implies(self.inlist(I[m], S[lst]), self.grants(L[lv], I[m])))
            R("closure:art109/art197/art221.2/art226.1",
              z3.Implies(self.grants(L[lv], I[m]), z3.Or([self.inlist(I[m], S[lst]) for lst, _ in sources])))
        # art58 / sch5.35 (C-residual = R1): a matter in no list belongs to the federation.
        for m in self.items:
            listed = z3.Or([self.inlist(I[m], S[lst]) for lst in LISTS])
            R("residual:def", self.residual(I[m]) == z3.Not(listed))
            for rid in RESIDUAL_RULES:
                R(rid, z3.Implies(self.residual(I[m]), self.power(L["federation"], I[m])))
            for lv in LEVELS:
                # power = a grant from a list, or the residual default (federation only)
                via_res = [self.residual(I[m])] if (lv == "federation" and
                                                    not set(RESIDUAL_RULES) <= self.drop) else []
                R("power:def", z3.Implies(self.grants(L[lv], I[m]), self.power(L[lv], I[m])))
                R("power:def", z3.Implies(self.power(L[lv], I[m]),
                                          z3.Or([self.grants(L[lv], I[m])] + via_res)))
        # art57.6 / art57.7: priority on concurrent matters (C-excl-conc = concurrent-operates)
        for hi, lo, m in product(LEVELS, LEVELS, self.items):
            why = []
            for rid, lsts, up, downs in PRIORITY_RULES:
                if hi == up and lo in downs and rid not in self.drop:
                    cond = z3.Or([self.inlist(I[m], S[x]) for x in lsts])
                    why.append(cond)
                    R(rid, z3.Implies(cond, self.prevails(L[hi], L[lo], I[m])))
            # no other priority rule exists in the Constitution (C-excl-excl = gap)
            self.ts.rule("priority:closure",
                         z3.Implies(self.prevails(L[hi], L[lo], I[m]),
                                    z3.Or(why) if why else z3.BoolVal(False)))
        # Ontology edges (matters.json, signed-off draft): same / broader / overlaps, symmetric.
        self.edges = {}
        for e in self.ont["edges"] + self.edits.get("add_edges", []):
            a, b = e["from"].split("#")[0], e["to"].split("#")[0]
            if a in self.I and b in self.I:
                self.edges.setdefault(frozenset((a, b)), []).append(e)
        for a, b in product(self.items, self.items):
            es = self.edges.get(frozenset((a, b))) if a != b else None
            self.ts.rule("ontology:edges", self.overlaps(I[a], I[b]) == z3.BoolVal(bool(es)))

    # ------------------------------------------------------------------------------------------
    def model(self):
        r, t = self.ts.check()
        assert r == z3.sat, r
        return self.ts.s.model()

    def ev(self, m, term) -> bool:
        return z3.is_true(m.eval(term, model_completion=True))

    def list_of(self, item):
        return self.schedule_of.get(item)

    def edge_kind_between(self, a, b):
        return [e["kind"] + (":" + e["from"].split("#")[0] + ">" + e["to"].split("#")[0])
                for e in self.edges.get(frozenset((a, b)), [])]
