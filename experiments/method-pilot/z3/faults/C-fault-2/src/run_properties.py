"""Check the protocol section 5 properties (except F2g) as Z3 satisfiability queries.

For each query: (1) check the premises (rules + inputs) are satisfiable, so no result is vacuous;
(2) assert the negation of the property; unsat = proved (with a subset-minimal unsat core of clause
IDs), sat = refuted (with a witness). Every query is saved as witnesses/<qid>.smt2, replayable with
`/opt/homebrew/bin/z3 -T:60 witnesses/<qid>.smt2`; F witnesses also as witnesses/<qid>.json,
replayable through the case path with `python src/replay.py witnesses/<qid>.json`.
Writes results/properties.toml and results/properties.json. Logs to runs/properties.log.
Usage: python src/run_properties.py [C|F1|F2 ...]
"""
from __future__ import annotations

import json
import sys
import time
from fractions import Fraction as Fr
from itertools import product
from math import lcm

import z3

from common import RESULTS, WITNESSES, Log, TrackedSolver, Z3_BIN, z3_to_fraction, frac_out
import c_model as CM
import c_queries as CQ
import f1_model as F1
import f2_model as F2

RECORDS: list[dict] = []
LOG: Log | None = None


def rel(p):
    return str(p.relative_to(WITNESSES.parent))


def run_query(ts: TrackedSolver, qid: str, negation, comment: str, want_core=True):
    """Premises sat? Then check negation. Returns (status, model|None, core, t, smt2path)."""
    ts.s.push()
    r0, t0 = ts.check()
    ts.s.pop()
    prem = str(r0)
    ts.s.push()
    ts.fact(negation)
    r, t = ts.check()
    core = []
    if r == z3.unsat and want_core:
        core = ts.minimal_core()
    model = ts.s.model() if r == z3.sat else None
    path = ts.smt2(WITNESSES / f"{qid}.smt2", comment, r)
    ts.s.pop()
    LOG(f"  {qid}: premises={prem} negation={r} t={t:.3f}s core={core}")
    return prem, r, model, core, t, path


def add(**kw):
    RECORDS.append(kw)


def klass(r, bound=None):
    if r == z3.unsat:
        return "proved" if bound is None else "checked within a stated bound"
    if r == z3.sat:
        return "refuted with a replayable witness"
    return "timeout or unknown"


# =================================================================================================
# C
# =================================================================================================
def props_C():
    LOG("C properties")
    cm = CM.CModel()
    ts = cm.ts
    I, L, S = cm.I, cm.L, cm.S
    m = z3.Const("m", cm.Item)
    # ---- C1 ----
    neg = z3.Not(z3.Or([cm.power(L[l], m) for l in CM.LEVELS]))
    prem, r, mdl, core, t, path = run_query(ts, "C1", neg, "C1: a matter with no competent level")
    # which matters depend on art58/sch5.35 alone
    alone = []
    ts.s.push()
    ts.fact(z3.And(cm.power(L["federation"], m), *[z3.Not(cm.grants(L[l], m)) for l in CM.LEVELS]))
    while ts.check()[0] == z3.sat:
        v = ts.s.model().eval(m, model_completion=True)
        alone.append(str(v))
        ts.fact(m != v)
    ts.s.pop()
    add(id="C1", kind="L", slice="C", readings=dict(cm.r), premises=prem, result=klass(r), time_s=round(t, 3),
        unsat_core=core, witness="" if mdl is None else str(mdl.eval(m)),
        replay=f"{Z3_BIN} -T:60 {rel(path)}",
        art58_alone=alone,
        note="Matters are the 118 schedule items plus UNLISTED (any subject in no list). Under R1 only "
             f"UNLISTED depends on art58/sch5.35 alone: {alone}.")
    # ---- C2 ----
    m1, m2 = z3.Consts("m1 m2", cm.Item)
    s1, s2 = z3.Consts("s1 s2", cm.List)
    q = z3.And(cm.inlist(m1, s1), cm.inlist(m2, s2), cm.exclusive(s1), cm.exclusive(s2), s1 != s2,
               z3.Or(m1 == m2, cm.overlaps(m1, m2)))
    prem, r, mdl, core, t, path = run_query(ts, "C2", q, "C2: a matter in two exclusive lists, directly or via an ontology edge")
    wit = []
    ts.s.push()
    ts.fact(q)
    t_enum = time.perf_counter()
    while ts.check()[0] == z3.sat:
        mm = ts.s.model()
        a, b = str(mm.eval(m1)), str(mm.eval(m2))
        wit.append(sorted([a, b]))
        A, B = I[a], I[b]
        ts.fact(z3.Not(z3.Or(z3.And(m1 == A, m2 == B), z3.And(m1 == B, m2 == A))))
    ts.s.pop()
    wit.sort()
    edge_ids = {}
    for a, b in wit:
        edge_ids[f"{a}~{b}"] = [e["id"] for e in cm.edges.get(frozenset((a, b)), [])]
    (WITNESSES / "C2.witnesses.json").write_text(json.dumps(edge_ids, indent=1))
    add(id="C2", kind="L", slice="C", readings=dict(cm.r), premises=prem, result=klass(r), time_s=round(t, 3),
        unsat_core=[], witness=f"{len(wit)} pairs; first {wit[0] if wit else None}; all in witnesses/C2.witnesses.json "
        f"(enumeration {time.perf_counter() - t_enum:.1f}s)",
        replay=f"{Z3_BIN} -T:60 {rel(path)}",
        cause="the law: the Constitution names the same or overlapping subjects in two exclusive lists "
              "(as curated in the signed matters.json edges); not a rounding or encoding artefact",
        n_witnesses=len(wit))
    # ---- C3 ----
    for rd in ("narrow", "broad"):
        cov = CQ.Coverage(cm, rd)
        f = z3.Const("f", cov.F)
        prem, r, mdl, core, t, path = run_query(cov.ts, f"C3-{rd}", z3.Not(cov.covered(f)),
                                                f"C3 ({rd}): an LGOA s11 function no Schedule 8/9 item covers")
        unc = sorted(x for x in cov.funcs if not cov.is_covered(x))
        add(id="C3", kind="L", slice="C", readings={**cm.r, "C3-breadth": rd}, premises=prem, result=klass(r),
            time_s=round(t, 3), unsat_core=[], witness=f"{len(unc)} uncovered functions: {unc}",
            replay=f"{Z3_BIN} -T:60 {rel(path)}",
            cause="the law (LGOA s11 assigns functions that Schedules 8/9 do not name, on this reader's reading); "
                  "s11.5 functions are valid under C2-additional=valid-within-federal-competence, so a witness "
                  "is a coverage gap, not necessarily a defect", n_witnesses=len(unc))
    # ---- C4 ----
    l1, l2 = z3.Consts("l1 l2", cm.Level)
    conc = z3.Or(cm.inlist(m, S["sch7"]), cm.inlist(m, S["sch9"]))
    q = z3.And(conc, l1 != l2, cm.power(l1, m), cm.power(l2, m),
               z3.Not(cm.prevails(l1, l2, m)), z3.Not(cm.prevails(l2, l1, m)))
    prem, r, mdl, core, t, path = run_query(ts, "C4-listed", q, "C4: a concurrent (sch7/sch9) matter with no priority rule")
    add(id="C4", kind="L", slice="C", readings=dict(cm.r), premises=prem, result=klass(r), time_s=round(t, 3),
        unsat_core=core, witness="" if mdl is None else f"{mdl.eval(m)} {mdl.eval(l1)} {mdl.eval(l2)}",
        replay=f"{Z3_BIN} -T:60 {rel(path)}", scope="matters listed in Schedules 7 and 9",
        note="art57.6 and art57.7 settle every pair of levels on every listed concurrent matter.")
    # subjects shared through two exclusive lists (C-excl-excl = gap): report 'no priority rule'
    excl = lambda lv, it: z3.And(cm.grants(lv, it), z3.Or([z3.And(cm.inlist(it, S[s]), cm.exclusive(S[s])) for s in CM.LISTS]))
    q2 = z3.And(m1 != m2, cm.overlaps(m1, m2), l1 != l2, excl(l1, m1), excl(l2, m2),
                *[z3.Not(cm.prevails(a, b, x)) for a, b in ((l1, l2), (l2, l1)) for x in (m1, m2)])
    prem, r, mdl, core, t, path = run_query(ts, "C4-shared-exclusive", q2,
                                            "C4: a subject shared through two exclusive lists with no priority rule")
    n2 = 0
    ts.s.push(); ts.fact(q2)
    pairs = set()
    while ts.check()[0] == z3.sat and n2 < 1000:
        mm = ts.s.model()
        a, b = str(mm.eval(m1)), str(mm.eval(m2))
        pairs.add(tuple(sorted((a, b))))
        ts.fact(z3.Not(z3.Or(z3.And(m1 == I[a], m2 == I[b]), z3.And(m1 == I[b], m2 == I[a]))))
        n2 += 1
    ts.s.pop()
    add(id="C4", kind="L", slice="C", readings=dict(cm.r), premises=prem, result=klass(r), time_s=round(t, 3),
        unsat_core=core, witness=f"{len(pairs)} subject pairs with no priority rule, e.g. "
        f"{sorted(pairs)[:5]}; same pairs as C2", replay=f"{Z3_BIN} -T:60 {rel(path)}",
        scope="subjects shared through two exclusive lists (ontology edges), C-excl-excl=gap",
        cause="the law: art57.6/57.7 cover only clauses (3) and (5); the conflict goes to the Constitutional Bench",
        n_witnesses=len(pairs))


# =================================================================================================
# F1
# =================================================================================================
ROYALTY_PATTERNS = [({"P1": 1}, {"M1": 1}), ({"P1": 1}, {"M1": 3, "M2": 1}), ({"P1": 1}, {"M1": 1, "M2": 1, "M3": 1}),
                    ({"P1": 1}, {"M1": 5, "M2": 3, "M3": 2}), ({"P1": 2, "P2": 1}, {"M1": 1, "M2": 1})]


def f1_alloc(ts, prov, conv, tag, pool=None, table=None):
    pool = z3.Int(f"pool_{tag}") if pool is None else pool
    spec = (table or F1.PROVISIONS)[prov]
    out = F1.allocate(ts, spec["clause"], pool, spec["shares"], spec["holder"], conv, tag)
    return pool, out, spec


def props_F1(table=None):
    LOG("F1 properties")
    table = table or F1.PROVISIONS
    for prov, conv in product(list(table), ["largest-remainder", "holder-keeps", "D-act-silent"]):
        rd = {"F1-round": conv}
        spec = table[prov]
        d = lcm(*[s.denominator for s in spec["shares"].values()])
        n = {k: s.numerator * (d // s.denominator) for k, s in spec["shares"].items()}
        ratio = "/".join(str(n[k] * 100 // d) for k in n)
        # F1a: shares sum exactly to the pool
        ts = TrackedSolver(); pool, out, _ = f1_alloc(ts, prov, conv, "a", table=table)
        qid = f"F1a-{prov}-{conv}"
        prem, r, mdl, core, t, path = run_query(ts, qid, z3.Sum(list(out.values())) != pool, f"F1a {prov} {conv}")
        w = {} if mdl is None else {"pool": mdl.eval(pool).as_long(), **{k: mdl.eval(v).as_long() for k, v in out.items()}}
        if w:
            (WITNESSES / f"{qid}.json").write_text(json.dumps({"kind": "F1", "provision": prov, "readings": rd, "pool": w["pool"]}))
        add(id="F1a", kind="L", slice="F1", readings={**rd, "provision": prov, "ratio": ratio}, premises=prem,
            result=klass(r) if prem == "sat" else "refuted with a replayable witness", time_s=round(t, 3),
            unsat_core=core, witness=json.dumps(w), replay=f"{Z3_BIN} -T:60 {rel(path)}")
        # F1b: non-negative, and monotone in the pool
        ts = TrackedSolver(); pool, out, _ = f1_alloc(ts, prov, conv, "b", table=table)
        prem, r, mdl, core, t, path = run_query(ts, f"F1b-nonneg-{prov}-{conv}", z3.Or([v < 0 for v in out.values()]),
                                                f"F1b non-negative {prov} {conv}")
        add(id="F1b", kind="L", slice="F1", readings={**rd, "provision": prov, "part": "non-negative"}, premises=prem,
            result=klass(r), time_s=round(t, 3), unsat_core=core, witness="", replay=f"{Z3_BIN} -T:60 {rel(path)}")
        ts = TrackedSolver()
        p1, o1, _ = f1_alloc(ts, prov, conv, "m1", table=table)
        p2, o2, _ = f1_alloc(ts, prov, conv, "m2", table=table)
        qid = f"F1b-mono-{prov}-{conv}"
        prem, r, mdl, core, t, path = run_query(ts, qid, z3.And(p1 <= p2, z3.Or([o1[k] > o2[k] for k in o1])),
                                                f"F1b monotone {prov} {conv}")
        w = ""
        if mdl is not None:
            w = {"pool1": mdl.eval(p1).as_long(), "pool2": mdl.eval(p2).as_long(),
                 "shares1": {k: mdl.eval(v).as_long() for k, v in o1.items()},
                 "shares2": {k: mdl.eval(v).as_long() for k, v in o2.items()}}
            if conv != "D-act-silent":
                (WITNESSES / f"{qid}.json").write_text(json.dumps({"kind": "F1-mono", "provision": prov, "readings": rd,
                                                                  "pool1": w["pool1"], "pool2": w["pool2"]}))
            w = json.dumps(w)
        cause = ""
        if r == z3.sat:
            cause = ("rounding convention: the admissible class D only bounds each share; it does not fix a "
                     "selection, so two admissible allocations can be non-monotone" if conv == "D-act-silent"
                     else "rounding convention (holder-keeps), not the law: the exact shares are monotone"
                     if conv == "holder-keeps" else "rounding convention (largest remainder: the Alabama paradox), not the law")
        add(id="F1b", kind="L", slice="F1", readings={**rd, "provision": prov, "part": "monotone"}, premises=prem,
            result=klass(r), time_s=round(t, 3), unsat_core=core, witness=w, cause=cause,
            replay=f"{Z3_BIN} -T:60 {rel(path)}" + (f" ; python src/replay.py {rel(WITNESSES / (qid + '.json'))}"
                                                     if mdl is not None and conv != "D-act-silent" else ""))
        # F1c: each share within one paisa of its exact ratio share, and exact when that is whole
        ts = TrackedSolver(); pool, out, _ = f1_alloc(ts, prov, conv, "c", table=table)
        bad = z3.Or([z3.Or(d * out[k] - n[k] * pool >= d, n[k] * pool - d * out[k] >= d,
                           z3.And((n[k] * pool) % d == 0, d * out[k] != n[k] * pool)) for k in out])
        qid = f"F1c-{prov}-{conv}"
        prem, r, mdl, core, t, path = run_query(ts, qid, bad, f"F1c {prov} {conv}")
        w = "" if mdl is None else json.dumps({"pool": mdl.eval(pool).as_long(),
                                               **{k: mdl.eval(v).as_long() for k, v in out.items()}})
        if mdl is not None:
            (WITNESSES / f"{qid}.json").write_text(json.dumps({"kind": "F1", "provision": prov, "readings": rd,
                                                              "pool": mdl.eval(pool).as_long()}))
        add(id="F1c", kind="L", slice="F1", readings={**rd, "provision": prov, "ratio": ratio}, premises=prem,
            result=klass(r), time_s=round(t, 3), unsat_core=core, witness=w,
            cause="" if r != z3.sat else "rounding convention (the remainder goes to the holder), not the law",
            replay=f"{Z3_BIN} -T:60 {rel(path)}")
    # royalties: two-level division among affected units, for the weight vectors in the cases
    if "s7.2" not in table:
        return
    for conv in ["largest-remainder", "holder-keeps"]:
        for provs, locs in ROYALTY_PATTERNS:
            rd = {"F1-round": conv, "F1-dcc": "not-recipient"}
            tag = f"{'-'.join(f'{k}{v}' for k, v in {**provs, **locs}.items())}"

            def mk(ts, t):
                pool = z3.Int(f"pool_{t}")
                return pool, F1.royalty(ts, pool, provs, locs, 0, rd, tag=t, table=table)
            ts = TrackedSolver(); pool, out = mk(ts, "ra")
            prem, r, mdl, core, t, path = run_query(ts, f"F1a-roy-{tag}-{conv}", z3.Sum(list(out.values())) != pool, "F1a royalty")
            add(id="F1a", kind="L", slice="F1", readings={**rd, "provision": "s7.2+sch4.explanation1", "weights": f"{provs} {locs}"},
                premises=prem, result=klass(r, bound="weights"), time_s=round(t, 3), unsat_core=core,
                witness="" if mdl is None else str(mdl.eval(pool)), replay=f"{Z3_BIN} -T:60 {rel(path)}",
                bound="pool unbounded; weight vector fixed to the case file's")
            ts = TrackedSolver(); p1, o1 = mk(ts, "rm1"); p2, o2 = mk(ts, "rm2")
            qid = f"F1b-mono-roy-{tag}-{conv}"
            prem, r, mdl, core, t, path = run_query(ts, qid, z3.And(p1 <= p2, z3.Or([o1[k] > o2[k] for k in o1])), "F1b royalty monotone")
            w = "" if mdl is None else json.dumps({"pool1": mdl.eval(p1).as_long(), "pool2": mdl.eval(p2).as_long(),
                                                   "shares1": {k: mdl.eval(v).as_long() for k, v in o1.items()},
                                                   "shares2": {k: mdl.eval(v).as_long() for k, v in o2.items()}})
            add(id="F1b", kind="L", slice="F1", readings={**rd, "provision": "s7.2+sch4.explanation1", "weights": f"{provs} {locs}",
                "part": "monotone"}, premises=prem, result=klass(r, bound="weights"), time_s=round(t, 3), unsat_core=core,
                witness=w, replay=f"{Z3_BIN} -T:60 {rel(path)}", bound="pool unbounded; weight vector fixed",
                cause="" if r != z3.sat else "rounding convention, not the law")
            ts = TrackedSolver(); pool, out = mk(ts, "rc")
            exact = {"federation": (Fr(1, 2), 1)}
            Wp, Wl = sum(provs.values()), sum(locs.values())
            for k, w_ in provs.items():
                exact[k] = (Fr(1, 4) * Fr(w_, Wp), 1)
            for k, w_ in locs.items():
                exact[k] = (Fr(1, 4) * Fr(w_, Wl), 1)
            bad = z3.Or([z3.Or(fr.denominator * out[k] - fr.numerator * pool >= fr.denominator,
                               fr.numerator * pool - fr.denominator * out[k] >= fr.denominator) for k, (fr, _) in exact.items()])
            qid = f"F1c-roy-{tag}-{conv}"
            prem, r, mdl, core, t, path = run_query(ts, qid, bad, "F1c royalty within one paisa of exact")
            w = "" if mdl is None else json.dumps({"pool": mdl.eval(pool).as_long(),
                                                   **{k: mdl.eval(v).as_long() for k, v in out.items()}})
            add(id="F1c", kind="L", slice="F1", readings={**rd, "provision": "s7.2+sch4.explanation1", "weights": f"{provs} {locs}"},
                premises=prem, result=klass(r, bound="weights"), time_s=round(t, 3), unsat_core=core, witness=w,
                replay=f"{Z3_BIN} -T:60 {rel(path)}", bound="pool unbounded; weight vector fixed",
                cause="" if r != z3.sat else "rounding convention (rounding twice, at each division), not the law")


# =================================================================================================
# F2
# =================================================================================================
SCOPES = ["all-income", "employment-only", "literal-cliff"]
COMBOS = [{"F2-first-band-scope": s, **extra} for s in SCOPES for extra in (
    {}, {"F2-surcharge-base": "whole-d-band"}, {"F2-surcharge-base": "tiers-exclusive"},
    {"F2-surcharge": "percentage-points"})]


def f2_tp(ts, tag, status, readings, sched_data=None):
    spec = F2.STATUS[status]
    tp = F2.Taxpayer(tag)
    F2.encode(ts, tp, spec["schedule"], spec["exempt"], readings,
              sched_data=None if sched_data is None else sched_data[spec["schedule"]])
    ts.fact(F2.split_facts(tp, spec["split"]))
    ts.fact(tp.female == z3.BoolVal(spec["female"]))
    ts.fact(tp.resident == True)  # noqa: E712
    return tp


def top_rate(readings):
    r = {**F2.DEFAULT_READINGS, **readings}
    return Fr(39, 100) if r["F2-surcharge"] == "pct-of-rate" else Fr(3, 5)


def props_F2(sched_data=None, statuses=None, combos=None):
    LOG("F2 properties")
    statuses = statuses or list(F2.STATUS)
    combos = combos or COMBOS
    SD = sched_data or F2.SCHEDULES
    # ---- F2-wf: each income falls in exactly one band clause ----
    for sch in ("individual", "couple"):
        st = "individual-employment" if sch == "individual" else "couple-employment"
        ts = TrackedSolver(); tp = f2_tp(ts, "w", st, {}, sched_data)
        cnt = z3.Sum([z3.If(g, 1, 0) for g in tp.guards.values()])
        qid = f"F2wf-{sch}"
        prem, r, mdl, core, t, path = run_query(ts, qid, cnt != 1, f"F2-wf {sch}: band clauses partition income")
        w = "" if mdl is None else str(mdl.eval(tp.y))
        add(id="F2-wf", kind="L", slice="F2", readings={"schedule": sch}, premises=prem, result=klass(r), time_s=round(t, 3),
            unsat_core=core, witness=w, replay=f"{Z3_BIN} -T:60 {rel(path)}",
            note="Supplementary (not in protocol s5): the clauses' stated edges meet, so every income has exactly one clause; "
                 "together with sat premises this makes the tax a total function.",
            cause="" if r != z3.sat else "the (edited) text: two band clauses claim the same income, or none does")
    # ---- F2b: stated fixed amounts equal the lower bands at their rates ----
    for sch in ("individual", "couple"):
        S = SD[sch]
        c = S["clause"]
        ts = TrackedSolver()
        v = {k: z3.Real(f"{k}_{sch}") for k in ("a_hi", "b_lo", "c_lo", "d_lo", "rate_a", "rate_b", "rate_c",
                                                "fixed_b", "fixed_c", "fixed_d")}
        src = {"a_hi": "a", "rate_a": "a", "b_lo": "b", "rate_b": "b", "fixed_b": "b", "c_lo": "c", "rate_c": "c",
               "fixed_c": "c", "d_lo": "d", "fixed_d": "d"}
        for k, x in v.items():
            val = S[k]
            ts.rule(f"{c}.{src[k]}", x == (F2.Q(val) if isinstance(val, Fr) else z3.RealVal(val)))
        claim = z3.And(v["fixed_b"] == v["rate_a"] * v["a_hi"],
                       v["fixed_c"] == v["fixed_b"] + v["rate_b"] * (v["c_lo"] - v["b_lo"]),
                       v["fixed_d"] == v["fixed_c"] + v["rate_c"] * (v["d_lo"] - v["c_lo"]))
        qid = f"F2b-{sch}"
        prem, r, mdl, core, t, path = run_query(ts, qid, z3.Not(claim), f"F2b {sch}")
        w = ""
        if mdl is not None:
            ev = lambda e: frac_out(z3_to_fraction(mdl.eval(e)))
            w = json.dumps({"stated": {k: ev(v[k]) for k in ("fixed_b", "fixed_c", "fixed_d")},
                            "from_rates": {"fixed_b": ev(v["rate_a"] * v["a_hi"]),
                                           "fixed_c": ev(v["fixed_b"] + v["rate_b"] * (v["c_lo"] - v["b_lo"])),
                                           "fixed_d": ev(v["fixed_c"] + v["rate_c"] * (v["d_lo"] - v["c_lo"]))}})
        add(id="F2b", kind="L", slice="F2", readings={"schedule": sch}, premises=prem, result=klass(r), time_s=round(t, 3),
            unsat_core=core, witness=w, replay=f"{Z3_BIN} -T:60 {rel(path)}",
            cause="" if r != z3.sat else "the (edited) text: a stated fixed amount disagrees with the bands below it")
    # ---- F2a, F2c, F2d per status and reading combination ----
    for st, rd in product(statuses, combos):
        key = f"{st}-{'-'.join(rd.values())}"
        # F2a: tax(0) = 0 and tax >= 0
        ts = TrackedSolver(); tp = f2_tp(ts, "a", st, rd, sched_data)
        qid = f"F2a-{key}"
        prem, r, mdl, core, t, path = run_query(ts, qid, z3.Or(z3.And(tp.y == 0, tp.final != 0), tp.final < 0), f"F2a {key}")
        w = "" if mdl is None else str(mdl.eval(tp.y))
        if mdl is not None:
            (WITNESSES / f"{qid}.json").write_text(json.dumps({"kind": "F2-point", "status": st, "readings": rd,
                                                              "y": mdl.eval(tp.y).as_long()}))
        add(id="F2a", kind="L", slice="F2", readings={**rd, "status": st}, premises=prem, result=klass(r), time_s=round(t, 3),
            unsat_core=core, witness=w, replay=f"{Z3_BIN} -T:60 {rel(path)}")
        # F2c: non-decreasing (gap choices shared between the two incomes)
        ts = TrackedSolver(); a = f2_tp(ts, "p", st, rd, sched_data); b = f2_tp(ts, "q", st, rd, sched_data)
        ts.fact(z3.And(a.theta == b.theta, a.g == b.g))
        qid = f"F2c-{key}"
        prem, r, mdl, core, t, path = run_query(ts, qid, z3.And(a.y < b.y, a.final > b.final), f"F2c {key}")
        w = ""
        if mdl is not None:
            ev = lambda e: frac_out(z3_to_fraction(mdl.eval(e, model_completion=True)))
            wd = {"kind": "F2-pair", "status": st, "readings": rd, "y1": mdl.eval(a.y).as_long(), "y2": mdl.eval(b.y).as_long(),
                  "gap": {"theta": ev(a.theta), "g": str(mdl.eval(a.g, model_completion=True))},
                  "tax1": ev(a.final), "tax2": ev(b.final)}
            (WITNESSES / f"{qid}.json").write_text(json.dumps(wd))
            w = json.dumps(wd)
        add(id="F2c", kind="O", slice="F2", readings={**rd, "status": st}, premises=prem, result=klass(r), time_s=round(t, 3),
            unsat_core=core, witness=w, replay=f"{Z3_BIN} -T:60 {rel(path)}" +
            (f" ; python src/replay.py {rel(WITNESSES / (qid + '.json'))}" if mdl is not None else ""),
            cause="" if r != z3.sat else f"the reading {rd} of the law (not rounding: no rounding is applied)")
        # F2d: one more paisa never raises tax by more than the top marginal rate
        ts = TrackedSolver(); a = f2_tp(ts, "p", st, rd, sched_data); b = f2_tp(ts, "q", st, rd, sched_data)
        ts.fact(z3.And(a.theta == b.theta, a.g == b.g))
        qid = f"F2d-{key}"
        prem, r, mdl, core, t, path = run_query(ts, qid, z3.And(b.y == a.y + 1, b.final - a.final > F2.Q(top_rate(rd))),
                                                f"F2d {key}")
        w = ""
        if mdl is not None:
            ev = lambda e: frac_out(z3_to_fraction(mdl.eval(e, model_completion=True)))
            wd = {"kind": "F2-pair", "status": st, "readings": rd, "y1": mdl.eval(a.y).as_long(), "y2": mdl.eval(b.y).as_long(),
                  "gap": {"theta": ev(a.theta), "g": str(mdl.eval(a.g, model_completion=True))},
                  "tax1": ev(a.final), "tax2": ev(b.final), "limit": frac_out(top_rate(rd))}
            (WITNESSES / f"{qid}.json").write_text(json.dumps(wd))
            w = json.dumps(wd)
        add(id="F2d", kind="O", slice="F2", readings={**rd, "status": st}, premises=prem, result=klass(r), time_s=round(t, 3),
            unsat_core=core, witness=w, replay=f"{Z3_BIN} -T:60 {rel(path)}" +
            (f" ; python src/replay.py {rel(WITNESSES / (qid + '.json'))}" if mdl is not None else ""),
            cause="" if r != z3.sat else f"the reading {rd} of the law (not rounding)")
    # ---- F2e: the proviso lowers tax by exactly the 1% band amount ----
    for (plain, ex), scope in product((("individual-employment", "individual-exempt"), ("couple-employment", "couple-exempt")),
                                      SCOPES):
        rd = {"F2-first-band-scope": scope}
        ts = TrackedSolver(); a = f2_tp(ts, "n", plain, rd, sched_data); b = f2_tp(ts, "x", ex, rd, sched_data)
        ts.fact(z3.And(a.y == b.y, a.g == b.g))
        qid = f"F2e-{ex}-{scope}"
        edge = z3.RealVal(SD[F2.STATUS[plain]["schedule"]]["a_hi"])
        band_amount = F2.Q(SD[F2.STATUS[plain]["schedule"]]["rate_a"]) * F2.zmin(z3.ToReal(a.y), edge)
        prem, r, mdl, core, t, path = run_query(ts, qid, a.final - b.final != band_amount,
                                                f"F2e {ex} {scope}")
        w = ""
        if mdl is not None:
            ev = lambda e: frac_out(z3_to_fraction(mdl.eval(e, model_completion=True)))
            wd = {"kind": "F2-e", "status": plain, "exempt_status": ex, "readings": rd, "y": mdl.eval(a.y).as_long(),
                  "tax_plain": ev(a.final), "tax_exempt": ev(b.final)}
            (WITNESSES / f"{qid}.json").write_text(json.dumps(wd))
            w = json.dumps(wd)
        add(id="F2e", kind="L", slice="F2", readings={**rd, "status": ex}, premises=prem, result=klass(r), time_s=round(t, 3),
            unsat_core=core, witness=w, replay=f"{Z3_BIN} -T:60 {rel(path)}" +
            (f" ; python src/replay.py {rel(WITNESSES / (qid + '.json'))}" if mdl is not None else ""),
            note="claim: tax(non-exempt) - tax(exempt) = 1/100 x min(y, band (a) edge), all income employment income")
    # ---- F2f: the women's rebate applies only to resident women with remuneration income only ----
    for sch in ("individual", "couple"):
        for rb in ("whole-tax", "exclude-1pct"):
            rd = {"F2-womens-rebate": rb}
            ts = TrackedSolver(); tp = F2.Taxpayer("f")
            F2.encode(ts, tp, sch, "none", rd, sched_data=None if sched_data is None else sched_data[sch])
            only_if = z3.And(tp.final != tp.sched,
                             z3.Not(z3.And(tp.female, tp.resident, tp.oth == 0, z3.BoolVal(sch == "individual"))))
            qid = f"F2f-{sch}-{rb}"
            # premises: someone actually gets the rebate (individual) / the rules are satisfiable (couple)
            ts.s.push(); ts.fact(tp.final != tp.sched); pr, _ = ts.check(); ts.s.pop()
            prem, r, mdl, core, t, path = run_query(ts, qid, only_if, f"F2f {sch} {rb}")
            add(id="F2f", kind="L", slice="F2", readings={**rd, "schedule": sch}, premises=f"{prem}; rebate-applied premise {pr}",
                result=klass(r), time_s=round(t, 3), unsat_core=core,
                witness="" if mdl is None else str(mdl), replay=f"{Z3_BIN} -T:60 {rel(path)}",
                note="sex, residence and the income split are free; the property holds for every taxpayer")
    add(id="F2g", kind="O", slice="F2", readings={}, premises="", result="not attempted", time_s=0, unsat_core=[],
        witness="", replay="", note="needs FY 2083/84, withheld until every arm freezes (BRIEF phase 1 step 4)")


# =================================================================================================
def toml_str(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def adopted(rec):
    """Adopted readings, plus the first alternative of each pending dispute."""
    rd = rec["readings"]
    if rec["slice"] == "F2":
        return rd.get("F2-first-band-scope", "all-income") == "all-income" and \
            rd.get("F2-surcharge-base", "slice-wise") == "slice-wise" and \
            rd.get("F2-surcharge", "pct-of-rate") == "pct-of-rate" and \
            rd.get("F2-womens-rebate", "whole-tax") == "whole-tax"
    if rec["slice"] == "C":
        return rd.get("C3-breadth", "narrow") == "narrow"
    if rec["slice"] == "F1":
        return rd.get("F1-round") in ("D-act-silent", "largest-remainder")
    return True


def summary():
    out = {}
    for rec in RECORDS:
        s = out.setdefault(rec["id"], {"kind": rec["kind"], "adopted": {}, "all": {}})
        s["all"][rec["result"]] = s["all"].get(rec["result"], 0) + 1
        if adopted(rec):
            s["adopted"][rec["result"]] = s["adopted"].get(rec["result"], 0) + 1
    return out


def write_toml(path):
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Z3 arm: property results (protocol s5). One [[result]] per query.\n"
                "# result is one of: proved | refuted with a replayable witness | checked within a stated bound |\n"
                "#   timeout or unknown | not attempted. replay: run from the arm folder.\n"
                "# [[summary]] counts results per property, under the adopted readings (with the first\n"
                "# alternative of each pending dispute; F1-round: D-act-silent and largest-remainder) and over\n"
                "# every reading checked.\n\n")
        for pid, s in summary().items():
            f.write(f"[[summary]]\nid = {toml_str(pid)}\nkind = {toml_str(s['kind'])}\n"
                    f"adopted = {toml_str(json.dumps(s['adopted']))}\nall_readings = {toml_str(json.dumps(s['all']))}\n\n")
        for rec in RECORDS:
            f.write("[[result]]\n")
            for k, v in rec.items():
                if isinstance(v, bool):
                    f.write(f"{k} = {'true' if v else 'false'}\n")
                elif isinstance(v, (int, float)):
                    f.write(f"{k} = {v}\n")
                elif isinstance(v, list):
                    f.write(f"{k} = [{', '.join(toml_str(x if not isinstance(x, list) else json.dumps(x)) for x in v)}]\n")
                elif isinstance(v, dict):
                    f.write(f"{k} = {toml_str(json.dumps(v, sort_keys=True))}\n")
                else:
                    f.write(f"{k} = {toml_str(v)}\n")
            f.write("\n")


def main(argv, out_name="properties", **kw):
    global LOG
    LOG = Log(out_name)
    WITNESSES.mkdir(parents=True, exist_ok=True)
    which = argv or ["C", "F1", "F2"]
    t0 = time.perf_counter()
    for w in which:
        {"C": props_C, "F1": props_F1, "F2": props_F2}[w](**kw.get(w, {}))
    RESULTS.mkdir(parents=True, exist_ok=True)
    write_toml(RESULTS / f"{out_name}.toml")
    (RESULTS / f"{out_name}.json").write_text(json.dumps(RECORDS, indent=1, default=str))
    slow = [r for r in RECORDS if r.get("time_s", 0) > 60]
    LOG(f"{len(RECORDS)} results; max time {max((r.get('time_s', 0) for r in RECORDS), default=0)}s; over 60 s: {len(slow)}; "
        f"total {time.perf_counter() - t0:.1f}s")
    LOG("DONE")
    return RECORDS


if __name__ == "__main__":
    main(sys.argv[1:])
