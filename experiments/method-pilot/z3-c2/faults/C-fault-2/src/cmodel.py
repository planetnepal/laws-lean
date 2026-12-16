"""Z3 model of slice C: Constitution arts 57-58, Schedules 5-9, and LGOA s11.

Encoding choices (z3-c2):
  * Finite enumeration sorts for Level, Sched (schedule), Item (the 118 ontology nodes) and
    Fn (the 297 LGOA s11 functions). Every constitutional rule is a tracked assertion
    (assert_and_track with the clause ID as its name), so unsat cores name clauses.
  * Rules are written once as Python functions of an item and instantiated for every item
    (no per-item special cases). The schedule listing and the ontology edges are data.
  * Each dispute is an enumeration constant. Signed disputes default to the adopted
    alternative; pending ones (C2-dup, C2-s11.7, C3-breadth) are left free, so any answer
    that depends on them comes out as more than one model value, i.e. 'unsettled'.
  * Open-world matters (for C1 / art58) use an uninterpreted sort Matter with an
    uninterpreted membership relation in_item(Matter, Item).
"""
from z3 import (EnumSort, Function, BoolSort, Const, DeclareSort, Solver, And, Or, Not,
                Implies, If, BoolVal, sat, unsat, Bool)
import data

LEVEL_NAMES = data.LEVELS
Level, LEVELS = EnumSort("Level", LEVEL_NAMES)
FED, PROV, LOC = LEVELS
L = dict(zip(LEVEL_NAMES, LEVELS))
RANK = {"federation": 3, "province": 2, "local": 1}

Sched, SCHEDS = EnumSort("Sched", data.SCHEDS)
S = dict(zip(data.SCHEDS, SCHEDS))

Outcome, OUTCOMES = EnumSort("Outcome", ["valid", "invalid", "invalid_extent", "no_rule"])
O_VALID, O_INVALID, O_EXTENT, O_NORULE = OUTCOMES
OUTCOME_TEXT = {"valid": "valid", "invalid": "invalid",
                "invalid_extent": "invalid to the extent of the conflict",
                "no_rule": "no rule settles the conflict"}

# --- disputes (interpretation.md §1) ---------------------------------------------------------
DISPUTES = {
    # id: (alternatives as written in the packet, adopted alternative or None if pending)
    "C-excl": (["A", "B", "B-general-paramountcy"], "A"),
    "C-residual": (["R1", "R2", "R3"], "R1"),
    "C-excl-excl": (["gap", "scale-partition", "general-paramountcy"], "gap"),
    "C-excl-conc": (["concurrent-operates", "exclusive-prevails", "split-by-aspect"], "concurrent-operates"),
    "C2-dup": (["local-scale-exclusive", "by-constitutional-matter", "concurrent-prevails"], None),
    "C2-additional": (["valid-within-federal-competence", "invalid", "valid-in-full",
                       "covered-by-schedules"], "valid-within-federal-competence"),
    "C2-s11.4-subject-to": (["paramountcy", "enabling-law-required"], "paramountcy"),
    "C2-sch8-qualifier": (["tracks-overlap", "ineffective", "harmonisation"], "tracks-overlap"),
    "C2-s11.7": (["read-down", "delegated-legislation", "invalid-pro-tanto"], None),
    "C3-breadth": (["narrow", "broad"], None),
}
RSORT = {}
RVAL = {}
RCONST = {}
for _d, (_alts, _adopted) in DISPUTES.items():
    _srt, _vals = EnumSort("R_" + _d.replace("-", "_").replace(".", "_"),
                           [_d.replace(".", "_") + ":" + a for a in _alts])
    RSORT[_d] = _srt
    RVAL[_d] = dict(zip(_alts, _vals))
    RCONST[_d] = Const("reading_" + _d, _srt)


def R(d, alt):
    """Proposition: dispute d is read as alternative alt."""
    return RCONST[d] == RVAL[d][alt]


class CModel:
    _instances = 0

    def __init__(self):
        CModel._instances += 1
        sfx = "" if CModel._instances == 1 else str(CModel._instances)  # fresh sort names per model
        self.item_ids, self.sched_of = data.items_and_schedules()
        self.Item, ivals = EnumSort("Item" + sfx, self.item_ids)
        self.I = dict(zip(self.item_ids, ivals))
        self.edges = data.edges()
        self.fns = data.s11_functions()
        self.s11 = data.s11_table()
        self.Fn, fvals = EnumSort("Fn" + sfx, self.fns)
        self.F = dict(zip(self.fns, fvals))
        P = data.PROVISIONS
        self.P = P

        Item, Fn = self.Item, self.Fn
        self.sched = Function("sched" + sfx, Item, Sched)
        self.grant = Function("grant" + sfx, Level, Item, BoolSort())        # power(level, m) from a list
        self.exclusive = Function("exclusive" + sfx, Item, BoolSort())
        self.prevails = Function("prevails" + sfx, Level, Level, Item, BoolSort())  # a's law prevails over b's on i
        self.linked = Function("linked" + sfx, Item, Item, BoolSort())      # any ontology edge, symmetric
        self.broader = Function("broader" + sfx, Item, Item, BoolSort())    # 'broader' edge: from contains to
        self.same = Function("same" + sfx, Item, Item, BoolSort())          # 'same' edge, symmetric
        self.covers = Function("covers" + sfx, Fn, Item, BoolSort())        # C3: function covered by item
        self.covered = Function("covered" + sfx, Fn, BoolSort())

        self.facts = []  # (name, formula)
        self._build()

    # ------------------------------------------------------------------------------------------
    def fact(self, name, f):
        self.facts.append((name, f))

    def _build(self):
        I, P = self.I, self.P
        sched, grant, excl, prev = self.sched, self.grant, self.exclusive, self.prevails

        # Schedules 5-9: which list each item is in (data; source edits via data.SCHEDULE_OVERRIDES)
        for i, s in self.sched_of.items():
            self.fact("lists:" + s, sched(I[i]) == S[s])

        for i in self.item_ids:
            x = I[i]
            # art57.1 (sch5 header): federal power on Schedule 5 matters
            if P["art57.1"]:
                self.fact("art57.1", Implies(sched(x) == S["sch5"], grant(FED, x)))
            # art57.2 (sch6 header): provincial power on Schedule 6 matters
            if P["art57.2"]:
                self.fact("art57.2", Implies(sched(x) == S["sch6"], grant(PROV, x)))
            # art57.3 (sch7 header): federation and provinces, concurrent
            if P["art57.3"]:
                self.fact("art57.3", Implies(sched(x) == S["sch7"], And(grant(FED, x), grant(PROV, x))))
            # art57.4 (sch8 header): local power on Schedule 8 matters
            if P["art57.4"]:
                self.fact("art57.4", Implies(sched(x) == S["sch8"], grant(LOC, x)))
            # art57.5 (sch9 header): all three levels, concurrent
            if P["art57.5"]:
                self.fact("art57.5", Implies(sched(x) == S["sch9"],
                                             And(grant(FED, x), grant(PROV, x), grant(LOC, x))))
            # Closed grants (arts 109, 197, 221(2), 226(1), read with art57; dispute C-excl):
            # a level holds power from a list only through its own schedules.
            fed_src = [s for s, a in (("sch5", "art57.1"), ("sch7", "art57.3"), ("sch9", "art57.5")) if P[a]]
            prov_src = [s for s, a in (("sch6", "art57.2"), ("sch7", "art57.3"), ("sch9", "art57.5")) if P[a]]
            loc_src = [s for s, a in (("sch8", "art57.4"), ("sch9", "art57.5")) if P[a]]
            for lv, src in ((FED, fed_src), (PROV, prov_src), (LOC, loc_src)):
                self.fact("closed-grants(art109/197/221.2/226.1)",
                          Implies(grant(lv, x), Or([sched(x) == S[s] for s in src] or [BoolVal(False)])))
            # list kinds: sch5, sch6, sch8 are exclusive lists; sch7, sch9 concurrent (art57.1-57.5)
            self.fact("list-kinds(art57)", excl(x) == Or(sched(x) == S["sch5"], sched(x) == S["sch6"],
                                                          sched(x) == S["sch8"]))
            # art57.6: provincial and local law under 57(3)/(5) yields to federal law
            r6 = []
            if P["art57.6"]:
                self.fact("art57.6", Implies(Or(sched(x) == S["sch7"], sched(x) == S["sch9"]),
                                             prev(FED, PROV, x)))
                self.fact("art57.6", Implies(sched(x) == S["sch9"], prev(FED, LOC, x)))
                r6 = [(FED, PROV, Or(sched(x) == S["sch7"], sched(x) == S["sch9"])),
                      (FED, LOC, sched(x) == S["sch9"])]
            # art57.7: local law under 57(5) yields to provincial law
            r7 = []
            if P["art57.7"]:
                self.fact("art57.7", Implies(sched(x) == S["sch9"], prev(PROV, LOC, x)))
                r7 = [(PROV, LOC, sched(x) == S["sch9"])]
            # No other priority rule in art57 (57(6)/(7) are the only conflict rules).
            for a in LEVELS:
                for b in LEVELS:
                    srcs = [c for (aa, bb, c) in r6 + r7 if aa is a and bb is b]
                    self.fact("priority-closure(art57)", Implies(prev(a, b, x), Or(srcs or [BoolVal(False)])))

        # Ontology edges (matters.json), projected to items
        lk, br, sm = set(), set(), set()
        for (eid, kind, a, b, conf) in self.edges:
            if a not in I or b not in I or a == b:
                continue
            lk.add((a, b)); lk.add((b, a))
            if kind == "broader":
                br.add((a, b))
            if kind == "same":
                sm.add((a, b)); sm.add((b, a))
        for a in self.item_ids:
            for b in self.item_ids:
                self.fact("ontology", self.linked(I[a], I[b]) == BoolVal((a, b) in lk))
                self.fact("ontology", self.broader(I[a], I[b]) == BoolVal((a, b) in br))
                self.fact("ontology", self.same(I[a], I[b]) == BoolVal((a, b) in sm))
        self.edge_ids = {}
        for (eid, kind, a, b, conf) in self.edges:
            self.edge_ids.setdefault(frozenset((a, b)), []).append(f"{eid}:{kind}:{conf}")

        # LGOA s11 coverage (C3), per C3-breadth reading (interpretation §3 headings)
        for f in self.fns:
            h = data.heading_of(f)
            row = self.s11[h]
            for i in self.item_ids:
                n = i in row["narrow"]["items"] and f not in row["narrow"]["uncovered"]
                b = i in row["broad"]["items"] and f not in row["broad"]["uncovered"]
                self.fact("s11-coverage:" + h,
                          self.covers(self.F[f], I[i]) == If(R("C3-breadth", "narrow"), BoolVal(n), BoolVal(b)))
            # covered(f): some Schedule 8 or 9 item covers f (property C3's own definition)
            self.fact("C3-def", self.covered(self.F[f]) == Or(
                [And(self.covers(self.F[f], I[i]), Or(self.sched(I[i]) == S["sch8"], self.sched(I[i]) == S["sch9"]))
                 for i in self.item_ids]))

    # ------------------------------------------------------------------------------------------
    def solver(self, readings=None, track=False, default_signed=True):
        s = Solver()
        s.set("timeout", 60000)
        for k, (name, f) in enumerate(self.facts):
            if track:
                s.assert_and_track(f, Bool(f"{name}#{k}"))
            else:
                s.add(f)
        rd = dict(readings or {})
        if default_signed:
            for d, (alts, adopted) in DISPUTES.items():
                if adopted is not None and d not in rd:
                    rd[d] = adopted
        for d, alt in rd.items():
            s.add(R(d, alt))
        return s

    def group_solver(self, readings=None, default_signed=True):
        """Solver whose facts are guarded by one Boolean per clause group (and per reading), for
        unsat cores over clause names: check with s.check(*groups.values())."""
        s = Solver()
        s.set("timeout", 60000)
        groups = {}
        for name, f in self.facts:
            if name not in groups:
                groups[name] = Bool("G[" + name + "]")
            s.add(Implies(groups[name], f))
        rd = dict(readings or {})
        if default_signed:
            for d, (alts, adopted) in DISPUTES.items():
                if adopted is not None and d not in rd:
                    rd[d] = adopted
        for d, alt in rd.items():
            gname = f"reading:{d}={alt}"
            groups[gname] = Bool("G[" + gname + "]")
            s.add(Implies(groups[gname], R(d, alt)))
        return s, groups

    # Small helpers ----------------------------------------------------------------------------
    def it(self, i):
        return self.I[i]

    def sched_is(self, x, *names):
        return Or([self.sched(x) == S[n] for n in names])
