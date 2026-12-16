"""Properties C1-C4 as satisfiability queries (protocol §5), with premise checks, witnesses,
replay and unsat cores over clause groups.

Usage:
  python src/props.py [OUTDIR]                 # check all, write OUTDIR/properties.toml and witnesses
  python src/props.py --replay PROP ARGS...    # replay one witness (prints sat/unsat)
     C1-open  READING                          e.g. --replay C1-open R1   (expects unsat unless art58 deleted)
     C2       ITEM_I ITEM_J                    e.g. --replay C2 sch5.4 sch6.1
     C3       BREADTH FN                       e.g. --replay C3 narrow s11.2.d.4
     C4a      ITEM LEVEL1 LEVEL2               e.g. --replay C4a sch9.3 federation local
     C4b      ITEM_I LEVEL1 ITEM_J LEVEL2 [C-excl-excl alt]
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data  # noqa: E402
from z3 import (Const, DeclareSort, Function, BoolSort, Bool, And, Or, Not, Implies, BoolVal,  # noqa: E402
                Solver, sat, unsat, Distinct)
from cmodel import CModel, DISPUTES, R, L, LEVELS, FED, PROV, LOC, S, Level  # noqa: E402

PY = "<repo>/.venv/bin/python"
ARM = os.path.normpath(os.path.join(HERE, ".."))
LV = {str(v): n for n, v in L.items()}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(msg):
    print(now(), msg, flush=True)


def minimal_core(s, groups, extra=()):
    """Deletion-based subset-minimal core over the group assumptions."""
    assume = [g for g in groups.values()]
    r = s.check(*assume, *extra)
    if r != unsat:
        return None
    core = [c for c in s.unsat_core()]
    core_set = set(str(c) for c in core)
    cur = [g for g in assume if str(g) in core_set]
    i = 0
    while i < len(cur):
        trial = cur[:i] + cur[i + 1:]
        if s.check(*trial, *extra) == unsat:
            cur = trial
        else:
            i += 1
    return sorted(str(g)[2:-1] for g in cur)


def enumerate_models(s, terms, assume=(), limit=5000, symmetric=None):
    out = []
    s.push()
    while len(out) < limit:
        r = s.check(*assume)
        if r != sat:
            if r != unsat:
                out.append(("UNKNOWN", str(s.reason_unknown())))
            break
        m = s.model()
        vals = [m.eval(t, model_completion=True) for t in terms]
        out.append(vals)
        s.add(Or([t != v for t, v in zip(terms, vals)]))
        if symmetric:
            sv = symmetric(vals)
            s.add(Or([t != v for t, v in zip(terms, sv)]))
    s.pop()
    return out


# --- C1 open world: arbitrary matters and the residual rule -----------------------------------------
def c1_open(M, reading, groups_extra=True):
    """Satisfiable iff some matter has no competent level (art57 lists + art58/sch5.35)."""
    s, groups = M.group_solver({"C-residual": reading})
    Matter = DeclareSort("Matter")
    in_item = Function("in_item", Matter, M.Item, BoolSort())
    fedlaw = Function("mentioned_in_federal_law", Matter, BoolSort())
    unspec = Function("exercise_unspecified", Matter, BoolSort())
    power = Function("power", Level, Matter, BoolSort())
    m = Const("m", Matter)
    listed_items = [i for i in M.item_ids if i != "sch5.35"]
    unlisted = And([Not(in_item(m, M.I[i])) for i in listed_items])
    g = {}

    def guard(name, f):
        if name not in g:
            g[name] = Bool("G[" + name + "]")
        s.add(Implies(g[name], f))

    for lv in LEVELS:
        src = [And(in_item(m, M.I[i]), M.grant(lv, M.I[i])) for i in M.item_ids]
        # power(level, m): from a list item naming m (art57.1-57.5 via grant) or the residual rule
        guard("def:power", Implies(Or(src), power(lv, m)))
    if M.P["art58"]:
        # art58: matters in no list (limb a), or not specified to any level (limb b; R3 reads it wider)
        guard("art58", Implies(Or(unlisted, And(R("C-residual", "R3"), unspec(m))), power(FED, m)))
    if M.P["sch5.35"]:
        # sch5.35: same default stated in Schedule 5 (R1); R2 also needs federal law silent
        guard("sch5.35", in_item(m, M.I["sch5.35"]) ==
              And(unlisted, Or(Not(R("C-residual", "R2")), Not(fedlaw(m)))))
    else:
        pass
    groups.update(g)
    premises = s.check(*groups.values())
    s.add(And([Not(power(lv, m)) for lv in LEVELS]))
    t0 = time.time()
    r = s.check(*groups.values())
    secs = time.time() - t0
    res = {"premises": str(premises), "result": str(r), "secs": round(secs, 3)}
    if r == unsat:
        res["core"] = minimal_core(s, groups)
    elif r == sat:
        mod = s.model()
        res["witness"] = {"matter": "m (a matter)", "in_items": [i for i in M.item_ids
                          if str(mod.eval(in_item(m, M.I[i]), model_completion=True)) == "True"]}
    return res


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    wdir = os.path.join(ARM, "witnesses") if outdir.endswith("results") else os.path.join(outdir, "witnesses")
    os.makedirs(wdir, exist_ok=True)
    t0 = time.time()
    M = CModel()
    log(f"model built ({time.time()-t0:.1f}s)")
    report = {}

    # Premise satisfiability: free readings, and each alternative of each dispute on its own.
    prem = {}
    s, groups = M.group_solver({}, default_signed=False)
    prem["all readings free"] = str(s.check(*groups.values()))
    for d, (alts, _) in DISPUTES.items():
        for a in alts:
            s, groups = M.group_solver({d: a})
            prem[f"{d}={a}"] = str(s.check(*groups.values()))
    report["premises"] = prem
    log(f"premises: {sorted(set(prem.values()))}")

    # ---------------- C1 -----------------------------------------------------------------------
    s, groups = M.group_solver({})
    i = Const("i", M.Item)
    s.push()
    s.add(And([Not(M.grant(lv, i)) for lv in LEVELS]))
    t1 = time.time()
    r = s.check(*groups.values())
    c1_closed = {"query": "exists schedule item i: not grant(l,i) for every level l", "result": str(r),
                 "secs": round(time.time() - t1, 3)}
    if r == unsat:
        c1_closed["core"] = minimal_core(s, groups)
    else:
        c1_closed["witnesses"] = [str(v[0]) for v in enumerate_models(s, [i], groups.values())]
    s.pop()
    c1_open_res = {rd: c1_open(M, rd) for rd in ("R1", "R2", "R3")}
    # Which matters depend on art58 / sch5.35 alone: drop both, see which matters lose all power.
    saved = dict(M.P)
    data.PROVISIONS["art58"] = False
    data.PROVISIONS["sch5.35"] = False
    M2 = CModel()
    dep = c1_open(M2, "R1")
    data.PROVISIONS.update(saved)
    s2, g2 = M2.group_solver({})
    s2.add(And([Not(M2.grant(lv, Const("i", M2.Item))) for lv in LEVELS]))
    dep_nodes = str(s2.check(*g2.values()))
    report["C1"] = {"closed_world_items": c1_closed, "open_world": c1_open_res,
                    "without_art58_and_sch5.35": {"open_world": dep, "some_node_loses_all_power": dep_nodes}}
    log(f"C1 closed {c1_closed['result']} open {[v['result'] for v in c1_open_res.values()]} "
        f"without art58: open {dep['result']} nodes {dep_nodes}")

    # ---------------- C2 -----------------------------------------------------------------------
    s, groups = M.group_solver({})
    i, j = Const("i", M.Item), Const("j", M.Item)
    s.add(M.exclusive(i), M.exclusive(j), M.sched(i) != M.sched(j), M.linked(i, j))
    t1 = time.time()
    pairs = enumerate_models(s, [i, j], groups.values(), symmetric=lambda v: [v[1], v[0]])
    c2_secs = time.time() - t1
    order = {x: k for k, x in enumerate(M.item_ids)}
    wit = []
    for a, b in pairs:
        a, b = str(a), str(b)
        a, b = sorted((a, b), key=order.get)
        kinds = M.edge_ids.get(frozenset((a, b)), [])
        wit.append({"items": [a, b], "schedules": [M.sched_of[a], M.sched_of[b]], "edges": kinds,
                    "direct": any(":same:" in k for k in kinds)})
    wit.sort(key=lambda w: (order[w["items"][0]], order[w["items"][1]]))
    json.dump(wit, open(os.path.join(wdir, "C2.json"), "w"), indent=1)
    report["C2"] = {"result": "refuted" if wit else "proved", "n_witness_pairs": len(wit),
                    "n_direct_same": sum(w["direct"] for w in wit), "secs": round(c2_secs, 3),
                    "schedule_pairs": {}}
    for w in wit:
        k = "/".join(w["schedules"])
        report["C2"]["schedule_pairs"][k] = report["C2"]["schedule_pairs"].get(k, 0) + 1
    log(f"C2 witnesses {len(wit)} ({c2_secs:.1f}s)")

    # ---------------- C3 -----------------------------------------------------------------------
    report["C3"] = {}
    for br in ("narrow", "broad"):
        s, groups = M.group_solver({"C3-breadth": br})
        f = Const("f", M.Fn)
        s.add(Not(M.covered(f)))
        t1 = time.time()
        ws = enumerate_models(s, [f], groups.values())
        secs = time.time() - t1
        fns = sorted((str(v[0]) for v in ws), key=M.fns.index)
        json.dump(fns, open(os.path.join(wdir, f"C3-{br}.json"), "w"), indent=1)
        report["C3"][br] = {"result": "refuted" if fns else "proved", "n_uncovered": len(fns),
                            "uncovered": fns, "secs": round(secs, 3)}
    nset, bset = set(report["C3"]["narrow"]["uncovered"]), set(report["C3"]["broad"]["uncovered"])
    report["C3"]["both"] = sorted(nset & bset, key=M.fns.index)
    report["C3"]["only_narrow"] = sorted(nset - bset, key=M.fns.index)
    report["C3"]["only_broad"] = sorted(bset - nset, key=M.fns.index)
    # Observation: a broad reading should cover at least what the narrow one covers.
    report["C3"]["monotonicity_observation"] = {
        "query": "functions covered under narrow but not under broad",
        "witnesses": report["C3"]["only_broad"]}
    log(f"C3 narrow {len(nset)} broad {len(bset)} both {len(nset & bset)}")

    # ---------------- C4 -----------------------------------------------------------------------
    s, groups = M.group_solver({})
    i = Const("i", M.Item)
    l1, l2 = Const("l1", Level), Const("l2", Level)
    s.push()
    s.add(M.sched_is(i, "sch7", "sch9"), l1 != l2, M.grant(l1, i), M.grant(l2, i),
          Not(M.prevails(l1, l2, i)), Not(M.prevails(l2, l1, i)))
    s.add(Or([And(M.sched(i) == S[x]) for x in ("sch7", "sch9")]))
    t1 = time.time()
    r = s.check(*groups.values())
    c4a = {"query": "exists concurrent item i (sch7/sch9) and levels l1 != l2 both granted on i "
                    "with neither prevailing", "result": str(r), "secs": round(time.time() - t1, 3)}
    if r == unsat:
        c4a["core"] = minimal_core(s, groups)
    else:
        c4a["witnesses"] = [[str(x) for x in v] for v in enumerate_models(s, [i, l1, l2], groups.values())]
    s.pop()
    # Premise check for C4a: concurrent items with two granted levels exist.
    s.push()
    s.add(M.sched_is(i, "sch7", "sch9"), l1 != l2, M.grant(l1, i), M.grant(l2, i))
    c4a["premises"] = str(s.check(*groups.values()))
    s.pop()

    # C4b: a matter shared by two levels through the ontology (an edge between items of their lists).
    c4b = {}
    for alt in ("gap", "general-paramountcy", "scale-partition"):
        s, groups = M.group_solver({"C-excl-excl": alt})
        i, j = Const("i", M.Item), Const("j", M.Item)
        l1, l2 = Const("l1", Level), Const("l2", Level)
        unsettled = c4b_unsettled(M, i, j, l1, l2)
        s.add(i != j, M.linked(i, j), l1 != l2, M.grant(l1, i), M.grant(l2, j), unsettled)
        prem_s, prem_g = M.group_solver({"C-excl-excl": alt})
        prem_s.add(i != j, M.linked(i, j), l1 != l2, M.grant(l1, i), M.grant(l2, j))
        prem = str(prem_s.check(*prem_g.values()))
        t1 = time.time()
        ws = enumerate_models(s, [i, l1, j, l2], groups.values(),
                              symmetric=lambda v: [v[2], v[3], v[0], v[1]])
        secs = time.time() - t1
        rows = []
        for a, la, b, lb in ws:
            a, b, la, lb = str(a), str(b), LV[str(la)], LV[str(lb)]
            if order[a] > order[b]:
                a, la, b, lb = b, lb, a, la
            rows.append({"items": [a, b], "levels": [la, lb], "schedules": [M.sched_of[a], M.sched_of[b]],
                         "edges": M.edge_ids.get(frozenset((a, b)), [])})
        rows.sort(key=lambda w: (order[w["items"][0]], order[w["items"][1]]))
        json.dump(rows, open(os.path.join(wdir, f"C4b-{alt}.json"), "w"), indent=1)
        kinds = {}
        for w in rows:
            k = "/".join(w["schedules"])
            kinds[k] = kinds.get(k, 0) + 1
        c4b[alt] = {"premises": prem, "result": "refuted" if rows else "proved", "n_witnesses": len(rows),
                    "schedule_pairs": kinds, "secs": round(secs, 3)}
        if not rows:
            s2, g2 = M.group_solver({"C-excl-excl": alt})
            s2.add(i != j, M.linked(i, j), l1 != l2, M.grant(l1, i), M.grant(l2, j), unsettled)
            c4b[alt]["core"] = minimal_core(s2, g2)
    report["C4"] = {"concurrent_lists": c4a, "shared_through_ontology": c4b}
    log(f"C4a {c4a['result']} C4b " + ", ".join(f"{k}:{v['n_witnesses']}" for k, v in c4b.items()))
    report["total_secs"] = round(time.time() - t0, 1)
    json.dump(report, open(os.path.join(outdir, "properties.json"), "w"), indent=1)
    log(f"done in {report['total_secs']}s")
    return report


def c4b_unsettled(M, i, j, l1, l2):
    """No priority rule settles a conflict between l1's law (via item i) and l2's (via item j),
    where i and j are linked in the ontology (same subject in both)."""
    ex, g, prev, sch = M.exclusive, M.grant, M.prevails, M.sched

    def rule_on(k):  # 57(6)/(7) on a concurrent item that names both levels (C-excl-conc)
        return And(Not(ex(k)), g(l1, k), g(l2, k), Or(prev(l1, l2, k), prev(l2, l1, k)))
    shared_rule = Or(rule_on(i), rule_on(j),
                     # C-excl-conc exclusive-prevails: the exclusive listing wins (a rule)
                     And(R("C-excl-conc", "exclusive-prevails"), Or(ex(i), ex(j)), Or(Not(ex(i)), Not(ex(j)))))
    # C2-dup: Schedule 8 vs Schedule 9 -- every alternative gives a rule (specific item or 57(6)/(7))
    c2dup = Or(And(sch(i) == S["sch8"], sch(j) == S["sch9"]), And(sch(j) == S["sch8"], sch(i) == S["sch9"]))
    # C-excl-excl: both exclusive. gap: no rule; general-paramountcy: hierarchy; scale-partition:
    # the split is to be curated per subject and the ontology has no such curation -> no rule yet.
    # general-paramountcy (Art 133(1)) is a hierarchy "for every list", so it settles every pair.
    excl_rule = R("C-excl-excl", "general-paramountcy")
    return Not(Or(shared_rule, c2dup, excl_rule))


# --- replay ---------------------------------------------------------------------------------------
def replay(args):
    M = CModel()
    prop = args[0]
    if prop == "C1-open":
        res = c1_open(M, args[1])
        print(json.dumps(res))
        return
    if prop == "C2":
        s, gr = M.group_solver({})
        a, b = M.I[args[1]], M.I[args[2]]
        s.add(M.exclusive(a), M.exclusive(b), M.sched(a) != M.sched(b), M.linked(a, b))
    elif prop == "C3":
        s, gr = M.group_solver({"C3-breadth": args[1]})
        s.add(Not(M.covered(M.F[args[2]])))
    elif prop == "C4a":
        s, gr = M.group_solver({})
        a, l1, l2 = M.I[args[1]], L[args[2]], L[args[3]]
        s.add(M.grant(l1, a), M.grant(l2, a), Not(M.prevails(l1, l2, a)), Not(M.prevails(l2, l1, a)))
    elif prop == "C4b":
        alt = args[5] if len(args) > 5 else "gap"
        s, gr = M.group_solver({"C-excl-excl": alt})
        a, la, b, lb = M.I[args[1]], L[args[2]], M.I[args[3]], L[args[4]]
        s.add(M.linked(a, b), M.grant(la, a), M.grant(lb, b), c4b_unsettled(M, a, b, la, lb))
    else:
        raise SystemExit("unknown property " + prop)
    r = s.check(*gr.values())
    print(prop, " ".join(args[1:]), "->", r, "(sat = witness confirmed)")
    if r == unsat:
        print("core:", minimal_core(s, gr))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--replay":
        replay(sys.argv[2:])
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ARM, "results"))
