"""C queries: matter/level competence, LGOA s11 coverage, and validity of synthetic laws."""
from __future__ import annotations

import re

import z3

from common import TrackedSolver
import c_model as CM


# ------------------------------------------------------------------------------------------------
# (level, matter) cases
# ------------------------------------------------------------------------------------------------
def matter_outcome(cm: CM.CModel, m, item: str, level: str):
    I, L = cm.I, cm.L
    if item not in I:
        return {"unsupported": f"{item} is not a matter in this encoding"}
    if cm.ev(m, cm.grants(L[level], I[item])):
        lst = cm.list_of(item)
        kind = "exclusive" if cm.ev(m, cm.exclusive(cm.S[lst])) else "concurrent"
        yields = [hi for hi in CM.LEVELS if cm.ev(m, cm.prevails(L[hi], L[level], I[item]))]
        return {"power_from_this_item": True, "kind": kind, "yields_to": yields}
    over = sorted(j for j in cm.items if j != item
                  and cm.ev(m, cm.overlaps(I[item], I[j])) and cm.ev(m, cm.grants(L[level], I[j])))
    return {"power_from_this_item": False, "overlapping_items_that_give_power": over}


# ------------------------------------------------------------------------------------------------
# LGOA s11 coverage (property C3 and the function cases)
# ------------------------------------------------------------------------------------------------
class Coverage:
    """covered(f): the heading of f is linked by the reader to a Schedule 8 or 9 item,
    and f is not an uncovered witness under the C3-breadth reading.
      narrow: uncovered = reader A's witnesses, plus every broad witness (reading an item more
              narrowly never covers more);  broad: uncovered = reader B's witnesses."""

    def __init__(self, cm: CM.CModel, reading: str):
        self.cm = cm
        self.funcs, self.heading = CM.load_functions()
        A, B = CM.load_c3_witnesses()
        self.heading_items = CM.load_heading_items()
        self.F, consts = z3.EnumSort(CM.fresh("Fn"), self.funcs)
        self.Fc = dict(zip(self.funcs, consts))
        self.covered = z3.Function("covered", self.F, z3.BoolSort())
        self.unc_b = z3.Function("uncovered_broad", self.F, z3.BoolSort())
        self.unc_n = z3.Function("uncovered_narrow", self.F, z3.BoolSort())
        ts = TrackedSolver()
        self.ts = ts
        # Schedules 8 and 9 membership from the C model (with any fault edits).
        sch89 = {i for i in cm.items if cm.list_of(i) in ("sch8", "sch9")}
        for f in self.funcs:
            fc = self.Fc[f]
            ts.rule("C3:reader-B-witness", self.unc_b(fc) == z3.BoolVal(f in B))
            ts.rule("C3:reader-A-witness", z3.Implies(z3.BoolVal(f in A), self.unc_n(fc)))
            ts.rule("C3:narrow-includes-broad", z3.Implies(self.unc_b(fc), self.unc_n(fc)))
            ts.rule("C3:closure", z3.Implies(self.unc_n(fc), z3.Or(z3.BoolVal(f in A), self.unc_b(fc))))
            # the heading's Schedule items under this reading (reader A = narrow, reader B = broad)
            items = [i for i in self.heading_items.get(self.heading[f], {}).get(reading, []) if i in sch89]
            unc = self.unc_n(fc) if reading == "narrow" else self.unc_b(fc)
            ts.rule(f"s11:{self.heading[f]}", self.covered(fc) ==
                    z3.And(z3.BoolVal(bool(items)), z3.Not(unc)))
        r, _ = ts.check()
        assert r == z3.sat
        self.m = ts.s.model()

    def is_covered(self, f):
        return z3.is_true(self.m.eval(self.covered(self.Fc[f]), model_completion=True))


# ------------------------------------------------------------------------------------------------
# Synthetic laws
# ------------------------------------------------------------------------------------------------
STATUSES = ["valid", "invalid", "invalid to the extent of the conflict",
            "no rule settles the conflict", "unsettled"]


def translate_law_input(inp: dict) -> dict:
    """Translate the free-text parts of a law case into structured inputs (human translation step,
    recorded here so a reader can audit it)."""
    other = inp.get("other_law", "none").lower()
    out = {"enacted_by": inp["enacted_by"], "matters": list(inp["matters"]) or ["UNLISTED"],
           "other_level": None, "conflict": False, "other_head": None,
           "delegating_law": False, "assigned_function": None}
    if other.startswith("a federal"):
        out["other_level"] = "federation"
    elif other.startswith("a provincial"):
        out["other_level"] = "province"
    if out["other_level"]:
        out["conflict"] = ("conflicts with it" in other and "does not conflict" not in other) \
            or "capping" in other   # "capping water tariffs at Rs 30" vs a tariff of Rs 45
    mh = re.search(r"under (sch\d\.\d+)", other)
    if mh:
        out["other_head"] = mh.group(1)
    mf = re.search(r"LGOA s11\((\d)\)\((\w)\)", inp.get("law", ""))
    if mf:
        out["assigned_function"] = f"s11.{mf.group(1)}.{mf.group(2)}"
    return out


def law_outcome(cm: CM.CModel, inp: dict):
    x = translate_law_input(inp)
    r = cm.r
    I, L, S = cm.I, cm.L, cm.S
    ts = cm.ts
    E = x["enacted_by"]
    Ms = [m for m in x["matters"]]
    for mm in Ms:
        if mm not in I:
            return {"unsupported": f"matter {mm} not in this encoding"}, x
    St, st_consts = z3.EnumSort(CM.fresh("Status"), STATUSES)
    SV = dict(zip(STATUSES, st_consts))
    status = z3.Const(f"status_{id(inp)}", St)

    has_power = z3.And([cm.power(L[E], I[mm]) for mm in Ms])
    # LGOA s11(7) (C2-s11.7): local law-making on an assigned function outside Schedules 8/9.
    fed_power = z3.And([cm.power(L["federation"], I[mm]) for mm in Ms])
    if r["C2-s11.7"] == "delegated-legislation":
        deleg = z3.And(z3.BoolVal(E == "local" and x["assigned_function"] is not None), fed_power)
    elif r["C2-s11.7"] == "read-down":
        deleg = z3.And(z3.BoolVal(E == "local" and x["delegating_law"]), fed_power)
    else:  # invalid-pro-tanto: s11(7) gives nothing beyond Schedules 8 and 9
        deleg = z3.BoolVal(False)
    authority = z3.Or(has_power, deleg)

    # Operative matters for a conflict (C2-dup decides between a Schedule 8 and a Schedule 9 item
    # that the same law regulates and that the ontology links).
    operative = set(Ms)
    for a in Ms:
        for b in Ms:
            if cm.list_of(a) == "sch8" and cm.list_of(b) == "sch9" and frozenset((a, b)) in cm.edges:
                kinds = cm.edges[frozenset((a, b))]
                sch9_broader = any(e["kind"] == "broader" and e["from"].split("#")[0] == b for e in kinds)
                if r["C2-dup"] == "local-scale-exclusive" or (
                        r["C2-dup"] == "by-constitutional-matter" and sch9_broader):
                    operative.discard(b)      # the specific Schedule 8 item wins
                else:
                    operative.discard(a)      # the matter is concurrent: 57(6)/(7) apply
    L2 = x["other_level"]
    conflict = x["conflict"]
    if conflict:
        pairs = [(mm, x["other_head"] or mm) for mm in sorted(operative)]
        other_prev = z3.Or([cm.prevails(L[L2], L[E], I[mm]) for mm, _ in pairs])
        own_prev = z3.Or([cm.prevails(L[E], L[L2], I[mm]) for mm, _ in pairs])
        excl = lambda lv, it: z3.And(cm.grants(L[lv], I[it]),
                                     z3.Or([z3.And(cm.inlist(I[it], S[s]), cm.exclusive(S[s])) for s in CM.LISTS]))
        excl_excl = z3.Or([z3.And(excl(E, mm), excl(L2, h),
                                  z3.Or(z3.BoolVal(mm == h), cm.overlaps(I[mm], I[h]))) for mm, h in pairs])
    else:
        other_prev = own_prev = excl_excl = z3.BoolVal(False)
    order = {"federation": 0, "province": 1, "local": 2}

    q = TrackedSolver()
    q.s.add(ts.s.assertions())
    q.tracks = dict(ts.tracks)
    if r["C-excl"] == "A":
        # C-excl = A: a law outside the enacting legislature's own lists is invalid.
        q.rule("C-excl=A", z3.Implies(z3.Not(authority), status == SV["invalid"]))
        gate = authority
    else:
        # C-excl = B: lack of power matters only through a conflict with a higher law.
        q.rule("C-excl=B", z3.Implies(z3.And(z3.Not(authority), z3.BoolVal(not conflict)), status == SV["valid"]))
        q.rule("C-excl=B", z3.Implies(z3.And(z3.Not(authority), z3.BoolVal(conflict)),
                                      status == SV["invalid to the extent of the conflict"]))
        gate = authority
    nc = z3.And(gate, z3.BoolVal(not conflict))
    q.rule("valid:no-conflict", z3.Implies(nc, status == SV["valid"]))
    c = z3.And(gate, z3.BoolVal(conflict))
    q.rule("art57.6/57.7", z3.Implies(z3.And(c, other_prev), status == SV["invalid to the extent of the conflict"]))
    q.rule("art57.6/57.7", z3.Implies(z3.And(c, z3.Not(other_prev), own_prev), status == SV["valid"]))
    rest = z3.And(c, z3.Not(other_prev), z3.Not(own_prev))
    if r["C-excl-excl"] == "gap":
        q.rule("C-excl-excl=gap", z3.Implies(z3.And(rest, excl_excl), status == SV["no rule settles the conflict"]))
    elif r["C-excl-excl"] == "general-paramountcy":
        higher = z3.BoolVal(L2 is not None and order[L2] < order[E])
        q.rule("C-excl-excl=general-paramountcy", z3.Implies(z3.And(rest, excl_excl),
               status == z3.If(higher, SV["invalid to the extent of the conflict"], SV["valid"])))
    else:
        q.rule("C-excl-excl=scale-partition", z3.Implies(z3.And(rest, excl_excl), status == SV["unsettled"]))
    # a conflicting law with no power over the matter and no priority rule does not displace it
    q.rule("valid:other-law-lacks-priority", z3.Implies(z3.And(rest, z3.Not(excl_excl)), status == SV["valid"]))
    res, _ = q.check()
    if res != z3.sat:
        return {"unsupported": f"rules inconsistent: {q.core()}"}, x
    val = str(q.s.model().eval(status, model_completion=True))
    q.fact(status != SV[val])
    res2, _ = q.check()
    if res2 != z3.unsat:
        return {"unsupported": "status not determined by the rules"}, x
    if val == "unsettled":
        return {"unsettled": "depends on where the split between the levels is drawn"}, x
    return {"law": val}, x
