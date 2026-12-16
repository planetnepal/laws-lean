"""Queries over the slice C model: matter powers, law validity, LGOA function coverage."""
import time
from z3 import (And, Or, Not, If, BoolVal, Bool, Const, sat, unsat, is_true, is_false)
from cmodel import (CModel, L, LEVELS, FED, PROV, LOC, RANK, S, R, O_VALID, O_INVALID, O_EXTENT,
                    O_NORULE, OUTCOME_TEXT, Outcome)


def all_values(s, term, limit=16):
    """All values `term` can take in models of s (enumerate and block). Returns (values, secs)."""
    t0 = time.time()
    vals = []
    s.push()
    while len(vals) < limit:
        r = s.check()
        if r == unsat:
            break
        if r != sat:
            vals.append(("UNKNOWN", str(s.reason_unknown())))
            break
        v = s.model().eval(term, model_completion=True)
        vals.append(v)
        s.add(term != v)
    s.pop()
    return vals, time.time() - t0


def entailed(s, prop):
    """True if prop holds in every model of s (s + not prop is unsat)."""
    s.push()
    s.add(Not(prop))
    r = s.check()
    s.pop()
    return r == unsat


# --- matter cases -------------------------------------------------------------------------------
def matter_case(M, s, item, level):
    if item not in M.I:
        return {"unsupported": f"{item} is not an item of Schedules 5-9 in this encoding"}
    x, lv = M.I[item], L[level]
    g, _ = all_values(s, M.grant(lv, x))
    if len(g) != 1:
        return {"unsettled": f"grant takes values {g}"}
    if is_true(g[0]):
        kind = "exclusive" if entailed(s, M.exclusive(x)) else (
            "concurrent" if entailed(s, Not(M.exclusive(x))) else None)
        ylds = [n for n, a in zip(["federation", "province", "local"], LEVELS)
                if entailed(s, M.prevails(a, lv, x))]
        return {"power_from_this_item": True, "kind": kind, "yields_to": ylds}
    # no power from this item: the items linked to it by an ontology edge that do give power
    j = Const("j", M.Item)
    s.push()
    s.add(M.linked(x, j), M.grant(lv, j))
    js, _ = all_values(s, j, limit=200)
    s.pop()
    names = {str(M.I[i]): i for i in M.item_ids}
    order = {i: k for k, i in enumerate(M.item_ids)}
    # listed in plain string order, the convention the case files use for these lists
    found = sorted(names[str(v)] for v in js)
    return {"power_from_this_item": False, "overlapping_items_that_give_power": found}


# --- synthetic laws ------------------------------------------------------------------------------
# Structured reading of each synthetic law's 'other_law' text (input encoding, not law):
# level of the other law, whether it conflicts, and any schedule item it is made under.
OTHER_LAW = {
    "none": None,
    "a provincial Act that conflicts with it": ("province", True, []),
    "a federal Act that conflicts with it": ("federation", True, []),
    "a provincial Act that conflicts with it, and no federal Act": ("province", True, []),
    "a provincial Act that does not conflict with it": ("province", False, []),
    "a federal Act under sch5.16 that conflicts with it": ("federation", True, ["sch5.16"]),
    "a provincial Act capping water tariffs at Rs 30": ("province", True, []),
    "no delegating law, and no conflicting law": None,
}
# A law whose only basis is a function the LGOA assigns (no schedule item): the s11 function.
LGOA_BASIS = {"A municipal law making associations register, with fines (LGOA s11(4)(l)).": "s11.4.l.2"}


def law_outcome(M, case_id, enacted_by, items, other, basis_fn):
    e = L[enacted_by]
    subj = list(dict.fromkeys(items + (other[2] if other else [])))
    X = [M.I[i] for i in subj]
    g, ex, sch, prev, br = M.grant, M.exclusive, M.sched, M.prevails, M.broader
    P = M.P
    unlisted = BoolVal(len(subj) == 0)
    fedlaw = Bool(f"{case_id}:federal_law_mentions_subject")     # for C-residual R2
    unspec = Bool(f"{case_id}:exercise_unspecified")             # for C-residual R3
    aspect = Bool(f"{case_id}:aspect_split_favours_concurrent")  # for C-excl-conc split-by-aspect
    split = Bool(f"{case_id}:scale_split_gives_enactor_the_part")  # for C-excl-excl scale-partition

    # Residual power: art58 (R1, R3 wider) and sch5.35 (R1; R2 narrower), federation only.
    resid = []
    if P["art58"]:
        resid.append(Or(unlisted, And(R("C-residual", "R3"), unspec)))
    if P["sch5.35"]:
        resid.append(And(unlisted, Or(Not(R("C-residual", "R2")), Not(fedlaw))))
    residual = Or(resid) if resid else BoolVal(False)

    def blocked(lv, i):
        # C-excl-conc: does an exclusive listing of the same subject for another level remove
        # lv's concurrent grant? (sch8/sch9 pairs are left to C2-dup.)
        alts = []
        for j in X:
            for lv2 in LEVELS:
                if lv2 is lv:
                    continue
                not_c2dup = Not(And(sch(j) == S["sch8"], sch(i) == S["sch9"]))
                alts.append(And(ex(j), g(lv2, j), Not(g(lv, j)), not_c2dup))
        hit = Or(alts) if alts else BoolVal(False)
        return And(hit, Or(R("C-excl-conc", "exclusive-prevails"),
                           And(R("C-excl-conc", "split-by-aspect"), Not(aspect))))

    def eg(lv, i):  # effective grant
        return And(g(lv, i), Or(ex(i), Not(blocked(lv, i))))

    def holds(lv):
        parts = [eg(lv, i) for i in X]
        if lv is FED:
            parts.append(residual)
        return Or(parts) if parts else BoolVal(False)

    power_ok = holds(e)
    if basis_fn is not None and enacted_by == "local":
        # C2-s11.7: delegated-legislation reads s11(7) as federal authority to legislate
        # locally on every assigned function -- effective where the federation holds the matter.
        power_ok = Or(power_ok, And(R("C2-s11.7", "delegated-legislation"), holds(FED)))

    if other is None or not other[1]:
        conflict, o = False, None
    else:
        conflict, o = True, L[other[0]]

    def no_power_branch():
        if not conflict:
            return O_VALID
        rank_higher = RANK[other[0]] > RANK[enacted_by]
        return If(R("C-excl", "B"), If(holds(o), O_EXTENT, O_VALID),
                  O_EXTENT if rank_higher else O_VALID)  # B-general-paramountcy

    if not conflict:
        return If(power_ok, O_VALID, If(R("C-excl", "A"), O_INVALID, no_power_branch()))

    # Conflict with another level's law on the same subject.
    shared = Or([And(eg(e, i), eg(o, i), Not(ex(i))) for i in X] or [BoolVal(False)])
    o_prev = Or([And(eg(e, i), eg(o, i), Not(ex(i)), prev(o, e, i)) for i in X] or [BoolVal(False)])
    e_prev = Or([And(eg(e, i), eg(o, i), Not(ex(i)), prev(e, o, i)) for i in X] or [BoolVal(False)])

    def specific_wins(lv):
        # C2-dup: the subject is in a Schedule 8 item (local) and a Schedule 9 item.
        if lv is not LOC:
            return BoolVal(False)
        pairs = [(a, b) for a in X for b in X if a is not b]
        dup = Or([And(sch(a) == S["sch8"], sch(b) == S["sch9"]) for a, b in pairs] or [BoolVal(False)])
        narrower = Or([And(sch(a) == S["sch8"], sch(b) == S["sch9"], br(b, a)) for a, b in pairs]
                      or [BoolVal(False)])
        return And(dup, Or(R("C2-dup", "local-scale-exclusive"),
                           And(R("C2-dup", "by-constitutional-matter"), narrower)))

    rank_o_higher = RANK[other[0]] > RANK[enacted_by]
    excl_excl = If(R("C-excl-excl", "gap"), O_NORULE,
                   If(R("C-excl-excl", "general-paramountcy"), O_EXTENT if rank_o_higher else O_VALID,
                      If(split, O_VALID, O_EXTENT)))
    resolution = If(specific_wins(e), O_VALID,
                    If(specific_wins(o), O_EXTENT,
                       If(shared, If(o_prev, O_EXTENT, If(e_prev, O_VALID, O_NORULE)),
                          excl_excl)))
    return If(Not(power_ok),
              If(R("C-excl", "A"), O_INVALID, no_power_branch()),
              If(Not(holds(o)), O_VALID, resolution))


def outcome_name(v):
    return str(v)


# --- LGOA function coverage ---------------------------------------------------------------------
def function_case(M, s, fn):
    vals, _ = all_values(s, M.covered(M.F[fn]))
    if len(vals) == 1:
        return {"covered": is_true(vals[0])}
    return {"unsettled": "covered depends on C3-breadth: " + ", ".join(str(v) for v in vals)}


def dup_kind(M, s, fn):
    """C2-dup: kind of a function listed under both s11(2) and s11(4)."""
    import data
    other = dict(data.C2_DUP_PAIRS + [(b, a) for a, b in data.C2_DUP_PAIRS]).get(fn)
    if other is None:
        return None
    f2 = fn if fn.startswith("s11.2") else other
    f4 = other if f2 == fn else fn
    i8 = M.s11[data.heading_of(f2)]["narrow"]["items"][0]   # the heading's own Schedule 8 item
    i9 = M.s11[data.heading_of(f4)]["narrow"]["items"][0]   # the heading's Schedule 9 item
    narrower = M.broader(M.I[i9], M.I[i8])
    kind = If(R("C2-dup", "local-scale-exclusive"), BoolVal(True),
              If(R("C2-dup", "by-constitutional-matter"), narrower, BoolVal(False)))
    vals, _ = all_values(s, kind)
    return {"pair": [f2, f4], "items": [i8, i9],
            "kind": sorted("exclusive" if is_true(v) else "concurrent" for v in vals)}
