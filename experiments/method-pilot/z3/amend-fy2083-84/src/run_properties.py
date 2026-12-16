"""Check the protocol section 5 F2 properties, both fiscal years, and F2g, as Z3 satisfiability queries.

For each query: (1) check the premises (rules + inputs) are satisfiable, so no result is vacuous;
(2) assert the negation of the property; unsat = proved (with a subset-minimal unsat core of clause
IDs), sat = refuted (with a witness). Every query is saved as witnesses/<qid>.smt2, replayable with
`/opt/homebrew/bin/z3 -T:60 witnesses/<qid>.smt2`; F witnesses also as witnesses/<qid>.json,
replayable through the case path with `python src/replay.py witnesses/<qid>.json`.
Witnesses go to witnesses/<fiscal year>/. F2g (FY 2083/84 minus FY 2082/83) and the per-input
totality check (F2-total, supplementary) are at the end.
Writes results/properties.toml and results/properties.json. Logs to runs/properties.log.
Usage: python src/run_properties.py [F2:fy2082-83|F2:fy2083-84|F2g|F2-total ...]
"""
from __future__ import annotations

import json
import sys
import time
from fractions import Fraction as Fr
from itertools import product

import z3

import common
from common import RESULTS, Log, TrackedSolver, Z3_BIN, z3_to_fraction, frac_out
import f2_model as F2

RECORDS: list[dict] = []
LOG: Log | None = None
FYCUR = F2.FY                      # the fiscal year whose properties are being checked
WITNESSES = common.WITNESSES / FYCUR


def set_year(fy):
    global FYCUR, WITNESSES
    FYCUR, WITNESSES = fy, common.WITNESSES / fy
    WITNESSES.mkdir(parents=True, exist_ok=True)


def rel(p):
    return str(p.relative_to(common.ROOT))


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
    RECORDS.append({"fy": FYCUR if FYCUR in F2.YEARS else "fy2083-84 minus fy2082-83", **kw})


def klass(r, bound=None):
    if r == z3.unsat:
        return "proved" if bound is None else "checked within a stated bound"
    if r == z3.sat:
        return "refuted with a replayable witness"
    return "timeout or unknown"


# =================================================================================================
# F2
# =================================================================================================
SCOPES = ["all-income", "employment-only", "literal-cliff"]
COMBOS = [{"F2-first-band-scope": s, **extra} for s in SCOPES for extra in (
    {}, {"F2-surcharge-base": "whole-d-band"}, {"F2-surcharge-base": "tiers-exclusive"},
    {"F2-surcharge": "percentage-points"})]
# FY 2083/84: F2-surcharge and F2-surcharge-base name FY 2082/83 only; the pending scope dispute remains.
COMBOS_BY_YEAR = {F2.FY: COMBOS, F2.FY_NEW: [{"F2-first-band-scope": s} for s in SCOPES]}


def f2_tp(ts, tag, status, readings, sched_data=None, fy=None):
    spec = F2.STATUS[status]
    tp = F2.Taxpayer(tag)
    F2.encode(ts, tp, spec["schedule"], spec["exempt"], readings,
              sched_data=None if sched_data is None else sched_data[spec["schedule"]], fy=fy or FYCUR)
    ts.fact(F2.split_facts(tp, spec["split"]))
    ts.fact(tp.female == z3.BoolVal(spec["female"]))
    ts.fact(tp.resident == True)  # noqa: E712
    return tp


def top_rate(readings):
    if FYCUR == F2.FY_NEW:   # fy2083-84:sch1.1.1.e: clause (d) 27% + 2 points
        T = F2.TABLES[F2.FY_NEW]["individual"]
        return T["rate_d"] + T["e_points"]
    r = {**F2.DEFAULT_READINGS, **readings}
    return Fr(39, 100) if r["F2-surcharge"] == "pct-of-rate" else Fr(3, 5)


def props_F2(sched_data=None, statuses=None, combos=None, fy=F2.FY):
    set_year(fy)
    LOG(f"F2 properties {fy}")
    statuses = statuses or list(F2.STATUS)
    combos = combos or COMBOS_BY_YEAR[fy]
    SD = sched_data or F2.TABLES[fy]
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
            F2.encode(ts, tp, sch, "none", rd, sched_data=None if sched_data is None else sched_data[sch], fy=fy)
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


# =================================================================================================
# F2g: FY 2083/84 minus FY 2082/83, per status and reading
# =================================================================================================
# The reference's worked year-over-year values (interpretation.md fy2083-84:formula), in paisa.
YOY_REF = {"individual-employment": {0: 0, 50_000_000: 0, 70_000_000: -1_800_000, 100_000_000: -7_500_000,
                                     200_000_000: -22_500_000, 500_000_000: -51_000_000, 600_000_000: -61_000_000},
           "couple-employment": {0: 0, 50_000_000: 0, 70_000_000: -900_000, 100_000_000: -5_600_000,
                                 200_000_000: -19_600_000, 500_000_000: -48_100_000, 600_000_000: -58_100_000}}


def yoy_pair(ts, status, rd, tag="g", shared_gaps=True):
    """Two taxpayer-years with the same status and income; returns (old, new, diff)."""
    old = f2_tp(ts, f"{tag}o", status, rd, fy=F2.FY)
    new = f2_tp(ts, f"{tag}n", status, rd, fy=F2.FY_NEW)
    ts.fact(new.y == old.y)
    if shared_gaps:  # the same couple and the same text gap ("as per clause (a)"): same choice both years
        ts.fact(z3.And(new.theta == old.theta, new.g == old.g))
    return old, new, new.final - old.final


def props_F2g(statuses=None, scopes=None):
    set_year("F2g")
    LOG("F2g: FY 2083/84 minus FY 2082/83")
    for st, scope in product(statuses or list(F2.STATUS), scopes or SCOPES):
        rd = {"F2-first-band-scope": scope}
        key = f"{st}-{scope}"
        t_all = 0.0
        # (1) nobody pays more in FY 2083/84, at any income (and any gap choice, shared across years)
        ts = TrackedSolver(); old, new, diff = yoy_pair(ts, st, rd)
        prem, r_pos, mdl, core_pos, t, path_pos = run_query(ts, f"F2g-pos-{key}", diff > 0, f"F2g {key}: FY 2083/84 tax above FY 2082/83")
        t_all += t
        pos_w = "" if mdl is None else json.dumps({"y": mdl.eval(old.y).as_long(),
                                                   "theta": str(mdl.eval(old.theta, model_completion=True))})
        # (2) the first income where the difference is not zero (Optimize; over gap choices)
        opt = TrackedSolver("opt"); o2, n2, d2 = yoy_pair(opt, st, rd)
        opt.fact(d2 != 0)
        h = opt.s.minimize(o2.y)
        r_opt, t = opt.check(); t_all += t
        ystar = opt.s.model().eval(o2.y).as_long() if r_opt == z3.sat else None
        regions, results = {}, [r_pos]
        if ystar is not None:
            # (3) zero on [0, y*-1] for every gap choice; (4) negative on [y*, inf) for every gap choice
            ts = TrackedSolver(); old, new, diff = yoy_pair(ts, st, rd)
            _, r_z, _, core_z, t, path_z = run_query(ts, f"F2g-zero-{key}", z3.And(old.y < ystar, diff != 0),
                                                     f"F2g {key}: nonzero below {ystar}")
            t_all += t
            ts = TrackedSolver(); old, new, diff = yoy_pair(ts, st, rd)
            _, r_n, mdl_n, core_n, t, path_n = run_query(ts, f"F2g-neg-{key}", z3.And(old.y >= ystar, diff >= 0),
                                                         f"F2g {key}: not negative from {ystar}")
            t_all += t
            results += [r_z, r_n]
            regions = {"positive": "none" if r_pos == z3.unsat else f"exists, e.g. {pos_w}",
                       "zero": f"[0, {ystar - 1}] paisa" + (" (proved)" if r_z == z3.unsat else " (NOT proved)"),
                       "negative": f"[{ystar}, inf) paisa" + (" (proved)" if r_n == z3.unsat else
                                                               f" (NOT throughout: {mdl_n.eval(old.y) if mdl_n else '?'})")}
            (WITNESSES / f"F2g-{key}.json").write_text(json.dumps(
                {"kind": "F2g-points", "status": st, "readings": rd, "ys": [0, ystar - 1, ystar, 600_000_000]}))
        # values at the reference's worked incomes (gap-free statuses only)
        vals = {}
        if st in YOY_REF and scope == "all-income":
            for y_, want in YOY_REF[st].items():
                ts = TrackedSolver(); old, new, diff = yoy_pair(ts, st, rd); ts.fact(old.y == y_)
                assert ts.check()[0] == z3.sat
                got = z3_to_fraction(ts.s.model().eval(diff, model_completion=True))
                vals[str(y_)] = {"ours": frac_out(got), "reference": want, "match": got == want}
        ok = all(x == z3.unsat for x in results)
        add(id="F2g", kind="O", slice="F2", readings={**rd, "status": st}, premises=prem,
            result="proved" if ok else ("refuted with a replayable witness" if z3.sat in results else "timeout or unknown"),
            time_s=round(t_all, 3), unsat_core=core_pos, witness=json.dumps(regions),
            first_nonzero_income=ystar, worked_values=json.dumps(vals),
            replay=f"{Z3_BIN} -T:60 {rel(path_pos)} ; python src/replay.py witnesses/F2g/F2g-{key}.json",
            note="claim: FY 2083/84 tax <= FY 2082/83 tax at every income; equal below the first nonzero income, "
                 "strictly lower from it on. Gap choices (couple apportionment theta, employment-only carry g) "
                 "are free but shared between the two years.")
    # sensitivity: gap choices independent across years (couple-one-exempt only has a gap under every scope)
    st = "couple-one-exempt"; rd = {"F2-first-band-scope": "all-income"}
    ts = TrackedSolver(); old, new, diff = yoy_pair(ts, st, rd, shared_gaps=False)
    prem, r, mdl, core, t, path = run_query(ts, f"F2g-pos-{st}-independent-gaps", diff > 0,
                                            "F2g couple-one-exempt, apportionment chosen independently per year")
    w = "" if mdl is None else json.dumps({"y": mdl.eval(old.y).as_long(),
                                           "theta_2082": str(mdl.eval(old.theta, model_completion=True)),
                                           "theta_2083": str(mdl.eval(new.theta, model_completion=True)),
                                           "diff": frac_out(z3_to_fraction(mdl.eval(diff, model_completion=True)))})
    add(id="F2g", kind="O", slice="F2", readings={**rd, "status": st, "gaps": "independent per year"}, premises=prem,
        result=klass(r), time_s=round(t, 3), unsat_core=core, witness=w, replay=f"{Z3_BIN} -T:60 {rel(path)}",
        note="sensitivity only: if the unspecified apportionment may differ between years, the text alone does not "
             "rule out a higher FY 2083/84 tax for a couple with one exempt spouse; not counted under the adopted readings")


# =================================================================================================
# F2-total (supplementary): per-input totality and determinism of the rules
# =================================================================================================
def skolem_totality(ts, outs):
    """Quantifier-free totality: read a candidate value for each output off the guarded rules
    (out == If(guard1, term1, If(guard2, term2, ...))), substitute, and ask whether some input breaks a
    rule. unsat = every input has a model (these terms), so the rules are total."""
    cand = {o.get_id(): [] for o in outs}
    for _, f in ts.rules:
        g, body = (f.arg(0), f.arg(1)) if z3.is_implies(f) else (z3.BoolVal(True), f)
        assert z3.is_eq(body) and body.arg(0).get_id() in cand, f
        cand[body.arg(0).get_id()].append((g, body.arg(1)))
    sk = {}
    for o in outs:
        t = z3.RealVal(0)
        for g, term in reversed(cand[o.get_id()]):
            t = z3.If(g, term, t)
        sk[o.get_id()] = (o, t)
    pairs = [(o, t) for o, t in sk.values()]
    for _ in range(len(outs) + 1):   # outputs refer to each other acyclically
        pairs = [(o, z3.substitute(t, *[(p, q) for p, q in pairs])) for o, t in pairs]
    body = z3.substitute(z3.And([f for _, f in ts.rules]), *pairs)
    s = z3.Solver(); s.set("timeout", common.TIMEOUT_MS)
    s.add(*ts.facts, z3.Not(body))
    t0 = time.perf_counter(); r = s.check()
    return r, time.perf_counter() - t0, s


def props_total(fys=None):
    """For every input (income, split, sex, residence, gap choices) the rules have a model for the outputs
    (totality: forall inputs exists outputs), and the tax is determined by the inputs (determinism).
    Totality is asked as an exists-forall query: inputs exist with no outputs satisfying the rules."""
    for fy in fys or F2.YEARS:
        set_year(fy)
        LOG(f"F2-total {fy}")
        for st, rd in product(list(F2.STATUS), COMBOS_BY_YEAR[fy] + [{"F2-womens-rebate": "exclude-1pct"}]):
            key = f"{st}-{'-'.join(rd.values())}"
            ts = TrackedSolver(); tp = f2_tp(ts, "t", st, rd)
            outs = [tp.exempt, tp.a_part, tp.sched, tp.final, tp.d_tax]
            rules = z3.And([f for _, f in ts.rules])
            s = z3.Solver(); s.set("timeout", common.TIMEOUT_MS)
            s.add(*ts.facts, z3.ForAll(outs, z3.Not(rules)))
            t0 = time.perf_counter(); r = s.check(); t = time.perf_counter() - t0
            method = "exists-forall"
            if r == z3.unknown:   # nonlinear (theta x income) under the quantifier: use the constructive check
                LOG(f"  {key}: exists-forall returned unknown in {t:.1f}s; constructive check instead")
                r, t_sk, s = skolem_totality(ts, outs); t += t_sk; method = "constructive (Skolem terms), after exists-forall unknown"
            w = ""
            if r == z3.sat:
                m = s.model(); w = json.dumps({"y": str(m.eval(tp.y)), "theta": str(m.eval(tp.theta, model_completion=True))})
            qid = f"F2total-{key}"
            (WITNESSES / f"{qid}.smt2").write_text(f"; F2-total {fy} {key}: inputs with no outputs (sat = a gap in the rules)\n"
                                                   + s.sexpr() + "\n(check-sat)\n")
            # determinism: two output sets for the same inputs with different final tax
            ts2 = TrackedSolver(); a = f2_tp(ts2, "u", st, rd); b = f2_tp(ts2, "v", st, rd)
            ts2.fact(z3.And(a.y == b.y, a.theta == b.theta, a.g == b.g))
            _, r2, m2, core2, t2, path2 = run_query(ts2, f"F2det-{key}", a.final != b.final, f"F2-det {fy} {key}")
            LOG(f"  {qid}: totality-negation={r} t={t:.3f}s; determinism-negation={r2}")
            ok = r == z3.unsat and r2 == z3.unsat
            add(id="F2-total", kind="L", slice="F2", readings={**rd, "status": st}, premises="n/a (exists-forall query)",
                method=method,
                result="proved" if ok else ("refuted with a replayable witness" if z3.sat in (r, r2) else "timeout or unknown"),
                time_s=round(t + t2, 3), unsat_core=core2, witness=w,
                replay=f"{Z3_BIN} -T:60 {rel(WITNESSES / (qid + '.smt2'))} ; {Z3_BIN} -T:60 {rel(path2)}",
                note="Supplementary (not in protocol s5; added in the amendment): for every input and gap choice the "
                     "rules have a solution (totality, exists-forall) and the tax is unique (determinism). Guards "
                     "against properties holding vacuously on inputs where contradictory rules have no model.")


# =================================================================================================
def toml_str(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def adopted(rec):
    """Adopted readings, plus the first alternative of each pending dispute."""
    rd = rec["readings"]
    if rec["slice"] == "F2":
        if rd.get("gaps") == "independent per year":   # F2g sensitivity run, not an adopted reading
            return False
        return rd.get("F2-first-band-scope", "all-income") == "all-income" and \
            rd.get("F2-surcharge-base", "slice-wise") == "slice-wise" and \
            rd.get("F2-surcharge", "pct-of-rate") == "pct-of-rate" and \
            rd.get("F2-womens-rebate", "whole-tax") == "whole-tax"
    return True


def summary():
    out = {}
    for rec in RECORDS:
        s = out.setdefault(f'{rec["fy"]} {rec["id"]}', {"kind": rec["kind"], "adopted": {}, "all": {}})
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
    which = argv or [f"F2:{F2.FY}", f"F2:{F2.FY_NEW}", "F2g", "F2-total"]
    t0 = time.perf_counter()
    for w in which:
        if w.startswith("F2:"):
            props_F2(fy=w[3:], **kw.get("F2", {}))
        else:
            {"F2g": props_F2g, "F2-total": props_total}[w](**kw.get(w, {}))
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
