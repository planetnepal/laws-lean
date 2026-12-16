"""The fiscal properties in Z3, and their cross-check against the Lean theorems.

Ported from the method pilot's Z3 property runners (experiments/method-pilot/z3/src/run_properties.py
for F1 and F2 in FY 2082/83, z3/amend-fy2083-84/src/run_properties.py for FY 2083/84 and F2g), now
on the app's models (z3_f1, z3_f2), so the band tables and sharing percentages come from
data/rules/np. Each query first checks that its premises are satisfiable (no vacuous result), then
asserts the negation of the property: unsat = proved (with a minimal unsat core of clause IDs),
sat = refuted (with a witness).

Properties (protocol s5 and the supplementary ones the pilot added):
  F1a  shares add up to the pool          F1b  shares are non-negative and monotone in the pool
  F1c  each share is less than one paisa from its exact value (and exact when that is whole)
  F1-units  royalty units: a column split among units by weight is admissible
  F2-wf  every income falls in exactly one band clause (on the band edges alone, not through the tax
         rules, which have no model where bands overlap)   F2b  stated fixed amounts follow from the bands
  F2a  tax(0) = 0 and tax >= 0            F2c  tax is non-decreasing in income
  F2d  one more paisa never adds more than the top marginal rate
  F2e  the first-band proviso lowers tax by exactly 1% of the first band
  F2f  only a resident woman with remuneration income only gets the rebate
  F2g  FY 2083/84 tax minus FY 2082/83 tax: never positive; zero below a first income, negative from it
  F2-couple=indiv  FY 2083/84: the couple's tax equals the individual's (one table)

`LEAN_CLAIMS` says, for every F1 and F2 theorem of the Lean backend, which Z3 queries state the
same thing and what Lean found (proved, or refuted by a counterexample). `cross_check` runs them and
reports any difference; `replay` runs every Z3 counterexample through Lean and Z3 as cases.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction as F
import json
from math import lcm
import re
import time
from typing import Callable

import z3

from app.rulesolve import z3_f1, z3_f2
from app.rulesolve.z3_common import Q, TrackedSolver, frac_out, log, z3_to_fraction

FY0, FY1 = "fy2082-83", "fy2083-84"
# status -> (table, first-band exemption, female, income split), as the signed cases set them
STATUS = {
    "individual-employment": ("individual", "none", False, "emp"),
    "individual-other": ("individual", "none", False, "oth"),
    "individual-exempt": ("individual", "all", False, "emp"),
    "woman-remuneration": ("individual", "none", True, "emp"),
    "woman-mixed": ("individual", "none", True, "mixed"),
    "couple-employment": ("couple", "none", False, "emp"),
    "couple-exempt": ("couple", "all", False, "emp"),
    "couple-one-exempt": ("couple", "one spouse", False, "emp"),
}
MIXED_OTHER = 10_000_000        # woman-mixed: the first Rs 1 lakh is other income
SCOPES = ["all-income", "employment-only", "literal-cliff"]
COMBOS = {FY0: [{"F2-first-band-scope": s, **x} for s in SCOPES for x in (
              {}, {"F2-surcharge-base": "whole-d-band"}, {"F2-surcharge-base": "tiers-exclusive"},
              {"F2-surcharge": "percentage-points"})],
          FY1: [{"F2-first-band-scope": s} for s in SCOPES]}   # (e) has one tier: the surcharge disputes do not arise
ROUNDINGS = ["largest-remainder", "holder-keeps", "D-act-silent"]
ROYALTY_PATTERNS = [({"P1": 1}, {"M1": 1}), ({"P1": 1}, {"M1": 3, "M2": 1}), ({"P1": 1}, {"M1": 1, "M2": 1, "M3": 1}),
                    ({"P1": 1}, {"M1": 5, "M2": 3, "M3": 2}), ({"P1": 2, "P2": 1}, {"M1": 1, "M2": 1})]
UNIT_WEIGHTS = [[1], [3, 1], [1, 1, 1], [5, 3, 2], [2, 1], [3, 1, 1], [7, 0, 2]]   # Lean's royalty_units_bounded
YOY_INCOMES = [0, 50_000_000, 70_000_000, 100_000_000, 200_000_000, 500_000_000, 600_000_000]


def _norm(rd: dict) -> dict:
    d = {**z3_f2.DEFAULT_READINGS, **z3_f1.DEFAULT_READINGS}
    return {k: v for k, v in sorted(rd.items()) if d.get(k) != v or k == "F1-round"}


def key(prop: str, fy: str | None, subject: str, readings: dict | None = None, **extra) -> str:
    return json.dumps([prop, fy, subject, _norm(readings or {}), {k: v for k, v in sorted(extra.items()) if v is not None}],
                      default=str)


def _verdict(r) -> str:
    return "proved" if r == z3.unsat else "refuted" if r == z3.sat else "unknown"


def prove(ts: TrackedSolver, negation, core: bool = True):
    """(premises satisfiable, verdict, model or None, minimal core)"""
    ts.s.push()
    prem = ts.check() == z3.sat
    ts.s.pop()
    ts.s.push()
    ts.fact(negation)
    r = ts.check()
    model = ts.s.model() if r == z3.sat else None
    c = ts.minimal_core() if r == z3.unsat and core else []
    ts.s.pop()
    return prem, _verdict(r), model, c


def _ev(m, e):
    return frac_out(z3_to_fraction(m.eval(e, model_completion=True)))


class Props:
    """Runs and caches property queries; `records` holds one record per query, by key."""

    def __init__(self, T1: dict, T2: dict):
        self.T1, self.T2 = T1, T2
        self.records: dict[str, dict] = {}

    def _rec(self, k: str, run: Callable[[], dict], **meta) -> dict:
        if k not in self.records:
            t0 = time.perf_counter()
            rec = {**meta, **run(), "key": k}
            rec["time_s"] = round(time.perf_counter() - t0, 3)
            self.records[k] = rec
        return self.records[k]

    # --- F2 -------------------------------------------------------------------------------------------
    def tp(self, ts, tag, fy, status, rd, gap=None):
        sch, ex, female, split = STATUS[status]
        tp = z3_f2.Taxpayer(tag)
        z3_f2.encode(ts, tp, self.T2[fy][sch], sch, ex, rd, fy)
        ts.fact({"emp": tp.oth == 0, "oth": tp.emp == 0,
                 "mixed": tp.oth == z3.If(tp.y <= MIXED_OTHER, tp.y, MIXED_OTHER)}[split])
        ts.fact(z3.And(tp.female == female, tp.resident))
        for g, v in (gap or {}).items():          # a fixed choice for a gap the text leaves open
            ts.fact(tp.g == v if g == "g" else tp.theta == Q(F(v)))
        return tp

    def top_rate(self, fy, rd) -> F:
        T = self.T2[fy]["individual"]
        sur = z3_f2.SURCHARGE[{**z3_f2.DEFAULT_READINGS, **rd}["F2-surcharge"]]
        return T["rate_d"] + max(v for (tier, s), v in T["extra"].items() if s == sur)

    def f2a(self, fy, st, rd, gap=None):
        def run():
            ts = TrackedSolver()
            tp = self.tp(ts, "a", fy, st, rd, gap)
            prem, v, m, core = prove(ts, z3.Or(z3.And(tp.y == 0, tp.final != 0), tp.final < 0))
            return {"premises": prem, "result": v, "core": core,
                    "witness": None if m is None else {"kind": "F2-point", "fy": fy, "status": st, "readings": rd,
                                                       "gap": gap, "y": m.eval(tp.y).as_long()}}
        return self._rec(key("F2a", fy, st, rd, gap=gap), run, id="F2a", fy=fy, subject=st, readings=rd, gap=gap)

    def _pair(self, fy, st, rd, gap):
        ts = TrackedSolver()
        a, b = self.tp(ts, "p", fy, st, rd, gap), self.tp(ts, "q", fy, st, rd, gap)
        ts.fact(z3.And(a.theta == b.theta, a.g == b.g))      # one taxpayer: the same gap choice at both incomes
        return ts, a, b

    def _pair_witness(self, m, fy, st, rd, gap, a, b, **extra):
        return {"kind": "F2-pair", "fy": fy, "status": st, "readings": rd, "y1": m.eval(a.y).as_long(),
                "y2": m.eval(b.y).as_long(), "gap": gap or {"theta": _ev(m, a.theta), "g": bool(m.eval(a.g, model_completion=True))},
                "tax1": _ev(m, a.final), "tax2": _ev(m, b.final), **extra}

    def f2c(self, fy, st, rd, gap=None):
        def run():
            ts, a, b = self._pair(fy, st, rd, gap)
            prem, v, m, core = prove(ts, z3.And(a.y < b.y, a.final > b.final))
            return {"premises": prem, "result": v, "core": core,
                    "witness": None if m is None else self._pair_witness(m, fy, st, rd, gap, a, b)}
        return self._rec(key("F2c", fy, st, rd, gap=gap), run, id="F2c", fy=fy, subject=st, readings=rd, gap=gap)

    def f2d(self, fy, st, rd, gap=None):
        lim = self.top_rate(fy, rd)

        def run():
            ts, a, b = self._pair(fy, st, rd, gap)
            prem, v, m, core = prove(ts, z3.And(b.y == a.y + 1, b.final - a.final > Q(lim)))
            return {"premises": prem, "result": v, "core": core, "limit": frac_out(lim),
                    "witness": None if m is None else self._pair_witness(m, fy, st, rd, gap, a, b, limit=frac_out(lim))}
        return self._rec(key("F2d", fy, st, rd, gap=gap), run, id="F2d", fy=fy, subject=st, readings=rd, gap=gap)

    def f2e(self, fy, schedule, scope):
        plain, ex = ("individual-employment", "individual-exempt") if schedule == "individual" else ("couple-employment", "couple-exempt")
        rd = {"F2-first-band-scope": scope}

        def run():
            ts = TrackedSolver()
            a, b = self.tp(ts, "n", fy, plain, rd), self.tp(ts, "x", fy, ex, rd)
            ts.fact(z3.And(a.y == b.y, a.g == b.g))
            T = self.T2[fy][schedule]
            band = Q(T["rate_a"]) * z3_f2.zmin(z3.ToReal(a.y), z3.RealVal(T["a_hi"]))
            prem, v, m, core = prove(ts, a.final - b.final != band)
            return {"premises": prem, "result": v, "core": core,
                    "witness": None if m is None else {"y": m.eval(a.y).as_long(), "tax_plain": _ev(m, a.final),
                                                       "tax_exempt": _ev(m, b.final)}}
        return self._rec(key("F2e", fy, schedule, rd), run, id="F2e", fy=fy, subject=schedule, readings=rd)

    def f2f(self, fy, schedule, rebate):
        rd = {"F2-womens-rebate": rebate}

        def run():
            ts = TrackedSolver()
            tp = z3_f2.Taxpayer("f")
            z3_f2.encode(ts, tp, self.T2[fy][schedule], schedule, "none", rd, fy)   # sex, residence, split free
            ts.s.push()
            ts.fact(tp.final != tp.sched)
            applies = ts.check() == z3.sat
            ts.s.pop()
            eligible = z3.And(tp.female, tp.resident, tp.oth == 0, z3.BoolVal(schedule == "individual"))
            prem, v, m, core = prove(ts, z3.And(tp.final != tp.sched, z3.Not(eligible)))
            return {"premises": prem, "result": v, "core": core, "rebate_applies": applies,
                    "witness": None if m is None else str(m)}
        return self._rec(key("F2f", fy, schedule, rd), run, id="F2f", fy=fy, subject=schedule, readings=rd)

    def f2wf(self, fy, schedule):
        st = "individual-employment" if schedule == "individual" else "couple-employment"

        def run():
            # on the band edges alone, without the tax rules: where two bands overlap the rules contradict
            # and have no model, so asserting them would make this hold vacuously there
            tp = self.tp(TrackedSolver(), "w", fy, st, {})
            ts = TrackedSolver()
            ts.fact(tp.y >= 0)
            prem, v, m, core = prove(ts, z3.Sum([z3.If(g, 1, 0) for g in tp.guards.values()]) != 1, core=False)
            return {"premises": prem, "result": v, "core": [],
                    "witness": None if m is None else {"y": m.eval(tp.y).as_long()}}
        return self._rec(key("F2-wf", fy, schedule), run, id="F2-wf", fy=fy, subject=schedule, readings={})

    def f2b(self, fy, schedule):
        def run():
            S = self.T2[fy][schedule]
            c = S["clause"]
            ts = TrackedSolver()
            src = {"a_hi": "a", "rate_a": "a", "rate_b": "b", "fixed_b": "b", "from_a": "b", "b_hi": "b",
                   "rate_c": "c", "fixed_c": "c", "c_hi": "c", "fixed_d": "d"}
            v = {k: z3.Real(f"{k}_{schedule}") for k in src}
            for k, x in v.items():
                ts.rule(f"{c}.{src[k]}", x == (Q(S[k]) if isinstance(S[k], F) else z3.RealVal(S[k])))
            claim = z3.And(v["fixed_b"] == v["rate_a"] * v["a_hi"], v["from_a"] == v["fixed_b"],
                           v["fixed_c"] == v["fixed_b"] + v["rate_b"] * (v["b_hi"] - v["a_hi"]),
                           v["fixed_d"] == v["fixed_c"] + v["rate_c"] * (v["c_hi"] - v["b_hi"]))
            prem, verdict, m, core = prove(ts, z3.Not(claim))
            return {"premises": prem, "result": verdict, "core": core, "witness": None if m is None else str(m)}
        return self._rec(key("F2b", fy, schedule), run, id="F2b", fy=fy, subject=schedule, readings={})

    def couple_eq(self, exempt: bool, fy=FY1):
        a_st, b_st = ("couple-exempt", "individual-exempt") if exempt else ("couple-employment", "individual-employment")

        def run():
            ts = TrackedSolver()
            a, b = self.tp(ts, "c", fy, a_st, {}), self.tp(ts, "i", fy, b_st, {})
            ts.fact(a.y == b.y)
            prem, v, m, core = prove(ts, a.final != b.final)
            return {"premises": prem, "result": v, "core": core,
                    "witness": None if m is None else {"y": m.eval(a.y).as_long()}}
        return self._rec(key("F2-couple=indiv", fy, a_st), run, id="F2-couple=indiv", fy=fy, subject=a_st, readings={})

    def _yoy(self, ts, st, rd, gap, tag="g", shared=True):
        old, new = self.tp(ts, f"{tag}o", FY0, st, rd, gap), self.tp(ts, f"{tag}n", FY1, st, rd, gap)
        ts.fact(new.y == old.y)
        if shared:          # the same taxpayer and the same text gap: the same choice in both years
            ts.fact(z3.And(new.theta == old.theta, new.g == old.g))
        return old, new, new.final - old.final

    def f2g(self, st, rd, gap=None):
        def run():
            ts = TrackedSolver()
            old, new, diff = self._yoy(ts, st, rd, gap)
            prem, nonpos, m, core = prove(ts, diff > 0)
            out = {"premises": prem, "nonpositive": nonpos, "core": core,
                   "witness": None if m is None else {"kind": "F2g", "status": st, "readings": rd, "gap": gap,
                                                      "y": m.eval(old.y).as_long(), "diff": _ev(m, diff)}}
            opt = TrackedSolver("opt")
            o2, _, d2 = self._yoy(opt, st, rd, gap)
            opt.fact(d2 != 0)
            opt.s.minimize(o2.y)
            ystar = opt.s.model().eval(o2.y).as_long() if opt.check() == z3.sat else None
            out["first_nonzero_income"] = ystar
            if ystar is not None:
                ts = TrackedSolver()
                old, new, diff = self._yoy(ts, st, rd, gap)
                out["zero_below"] = prove(ts, z3.And(old.y < ystar, diff != 0), core=False)[1]
                out["negative_from"] = prove(ts, z3.And(old.y >= ystar, diff >= 0), core=False)[1]
            out["result"] = "proved" if nonpos == "proved" and out.get("zero_below") == "proved" and \
                out.get("negative_from") == "proved" else "refuted" if "refuted" in (nonpos, out.get("zero_below"), out.get("negative_from")) else "unknown"
            if st in ("individual-employment", "couple-employment") and not _norm(rd) and not gap:
                vals = {}
                for y in YOY_INCOMES:
                    ts = TrackedSolver()
                    old, _, diff = self._yoy(ts, st, rd, gap)
                    ts.fact(old.y == y)
                    # unsat: the rules have no answer at this income (they contradict there)
                    vals[y] = z3_to_fraction(ts.s.model().eval(diff, model_completion=True)) if ts.check() == z3.sat else None
                out["worked_values"] = {str(y): None if v is None else frac_out(v) for y, v in vals.items()}
            return out
        return self._rec(key("F2g", None, st, rd, gap=gap), run, id="F2g", fy=f"{FY1} minus {FY0}", subject=st,
                         readings=rd, gap=gap)

    def f2g_independent_gaps(self):
        st, rd = "couple-one-exempt", {}

        def run():
            ts = TrackedSolver()
            old, new, diff = self._yoy(ts, st, rd, None, shared=False)
            prem, v, m, core = prove(ts, diff > 0)
            return {"premises": prem, "result": v, "nonpositive": v, "core": core,
                    "witness": None if m is None else {"y": m.eval(old.y).as_long(), "theta_2082": _ev(m, old.theta),
                                                       "theta_2083": _ev(m, new.theta), "diff": _ev(m, diff)},
                    "note": "sensitivity only: the apportionment may differ between years"}
        return self._rec(key("F2g", None, st, rd, gaps="independent per year"), run, id="F2g", fy=f"{FY1} minus {FY0}",
                         subject=st, readings={**rd, "gaps": "independent per year"})

    def tax_at(self, fy, st, rd, y, gap=None) -> F:
        """The tax for one status and income, with the gap choices fixed (must be unique)."""
        vals = []
        for sense in ("min", "max"):
            ts = TrackedSolver("opt")
            tp = self.tp(ts, "t", fy, st, rd, gap)
            ts.fact(tp.y == y)
            (ts.s.minimize if sense == "min" else ts.s.maximize)(tp.final)
            assert ts.check() == z3.sat
            vals.append(z3_to_fraction(ts.s.model().eval(tp.final, model_completion=True)))
        if vals[0] != vals[1]:
            raise ValueError(f"tax not settled for {fy} {st} {rd} {y} {gap}: {vals}")
        return vals[0]

    # --- F1 -------------------------------------------------------------------------------------------
    def _alloc(self, ts, prov, conv, tag):
        spec = self.T1[prov]
        pool = z3.Int(f"pool_{tag}")
        ts.fact(pool >= 0)
        out, _ = z3_f1.allocate(ts, spec["clause"], pool, spec["shares"], spec["holder"], conv, tag)
        return pool, out, spec

    def f1(self, prop, prov, conv):
        rd = {"F1-round": conv}

        def run():
            ts = TrackedSolver()
            if prop == "F1b-mono":
                p1, o1, _ = self._alloc(ts, prov, conv, "m1")
                p2, o2, _ = self._alloc(ts, prov, conv, "m2")
                prem, v, m, core = prove(ts, z3.And(p1 <= p2, z3.Or([o1[k] > o2[k] for k in o1])))
                w = None if m is None else {"kind": "F1-mono", "provision": prov, "readings": rd,
                                            "pool1": m.eval(p1).as_long(), "pool2": m.eval(p2).as_long(),
                                            "shares1": {k: m.eval(x).as_long() for k, x in o1.items()},
                                            "shares2": {k: m.eval(x).as_long() for k, x in o2.items()}}
                return {"premises": prem, "result": v, "core": core, "witness": w}
            pool, out, spec = self._alloc(ts, prov, conv, "x")
            d = lcm(*[s.denominator for s in spec["shares"].values()])
            n = {k: s.numerator * (d // s.denominator) for k, s in spec["shares"].items()}
            if prop == "F1a":
                neg = z3.Sum(list(out.values())) != pool
            elif prop == "F1b-nonneg":
                neg = z3.Or([x < 0 for x in out.values()])
            elif prop == "F1c":
                neg = z3.Or([z3.Or(d * out[k] - n[k] * pool >= d, n[k] * pool - d * out[k] >= d,
                                   z3.And((n[k] * pool) % d == 0, d * out[k] != n[k] * pool)) for k in out])
            else:
                raise ValueError(prop)
            prem, v, m, core = prove(ts, neg)
            w = None if m is None else {"kind": "F1", "provision": prov, "readings": rd, "pool": m.eval(pool).as_long(),
                                        "shares": {k: m.eval(x).as_long() for k, x in out.items()}}
            return {"premises": prem, "result": v, "core": core, "witness": w}
        return self._rec(key(prop, None, prov, rd), run, id=prop, fy=None, subject=prov, readings=rd)

    def royalty(self, prop, provs, locs, conv):
        rd = {"F1-round": conv, "F1-dcc": "not-recipient"}
        subject = f"s7.2 {json.dumps(provs)} {json.dumps(locs)}"

        def mk(ts, t):
            pool = z3.Int(f"pool_{t}")
            ts.fact(pool >= 0)
            out, _ = z3_f1.royalty(ts, pool, provs, locs, 0, rd, self.T1, tag=t)
            return pool, out

        def run():
            ts = TrackedSolver()
            if prop == "F1b-mono":
                p1, o1 = mk(ts, "m1")
                p2, o2 = mk(ts, "m2")
                prem, v, m, core = prove(ts, z3.And(p1 <= p2, z3.Or([o1[k] > o2[k] for k in o1])))
                w = None if m is None else {"kind": "F1-roy-mono", "provinces": provs, "locals": locs, "readings": rd,
                                            "pool1": m.eval(p1).as_long(), "pool2": m.eval(p2).as_long()}
                return {"premises": prem, "result": v, "core": core, "witness": w}
            pool, out = mk(ts, "x")
            if prop == "F1a":
                neg = z3.Sum(list(out.values())) != pool
            else:   # F1c: within one paisa of the exact two-level share
                Wp, Wl = sum(provs.values()), sum(locs.values())
                exact = {"federation": F(1, 2), **{k: F(1, 4) * F(w, Wp) for k, w in provs.items()},
                         **{k: F(1, 4) * F(w, Wl) for k, w in locs.items()}}
                neg = z3.Or([z3.Or(fr.denominator * out[k] - fr.numerator * pool >= fr.denominator,
                                   fr.numerator * pool - fr.denominator * out[k] >= fr.denominator) for k, fr in exact.items()])
            prem, v, m, core = prove(ts, neg)
            w = None if m is None else {"kind": "F1-roy", "provinces": provs, "locals": locs, "readings": rd,
                                        "pool": m.eval(pool).as_long()}
            return {"premises": prem, "result": v, "core": core, "witness": w}
        return self._rec(key(prop, None, subject, rd), run, id=prop, fy=None, subject=subject, readings=rd,
                         scope="pool unbounded; weights fixed")

    def units(self, ws, conv="largest-remainder"):
        rd = {"F1-round": conv}

        def run():
            ts = TrackedSolver()
            amount = z3.Int("amount")
            ts.fact(amount >= 0)
            W = sum(ws)
            shares = {f"u{i}": F(w, W) for i, w in enumerate(ws)}
            out, _ = z3_f1.allocate(ts, "sch4.explanation1", amount, shares, None, conv, "u")
            neg = z3.Or(z3.Sum(list(out.values())) != amount,
                        *[z3.Or(out[k] < 0, W * out[k] - w * amount >= W, w * amount - W * out[k] >= W)
                          for (k, w) in zip(out, ws)])
            prem, v, m, core = prove(ts, neg)
            return {"premises": prem, "result": v, "core": core,
                    "witness": None if m is None else {"amount": m.eval(amount).as_long()}}
        return self._rec(key("F1-units", None, json.dumps(ws), rd), run, id="F1-units", fy=None, subject=json.dumps(ws),
                         readings=rd, scope="every amount (Lean checks amounts 0..400)")

    # --- the pilot's sweep ------------------------------------------------------------------------------
    def sweep(self) -> list[dict]:
        t0 = time.perf_counter()
        for prov in self.T1:
            for conv in ROUNDINGS:
                for prop in ("F1a", "F1b-nonneg", "F1b-mono", "F1c"):
                    self.f1(prop, prov, conv)
        if "s7.2" in self.T1:
            for conv in ROUNDINGS[:2]:
                for provs, locs in ROYALTY_PATTERNS:
                    for prop in ("F1a", "F1b-mono", "F1c"):
                        self.royalty(prop, provs, locs, conv)
        log(f"F1 properties: {len(self.records)} queries, {time.perf_counter() - t0:.1f}s")
        for fy in sorted(self.T2):
            for sch in ("individual", "couple"):
                self.f2wf(fy, sch)
                self.f2b(fy, sch)
                for rb in ("whole-tax", "exclude-1pct"):
                    self.f2f(fy, sch, rb)
                for scope in SCOPES:
                    self.f2e(fy, sch, scope)
            for st in STATUS:
                for rd in COMBOS[fy]:
                    self.f2a(fy, st, rd)
                    self.f2c(fy, st, rd)
                    self.f2d(fy, st, rd)
            if fy == FY1:
                self.couple_eq(False)
                self.couple_eq(True)
            log(f"F2 properties {fy}: {len(self.records)} queries so far, {time.perf_counter() - t0:.1f}s")
        if {FY0, FY1} <= set(self.T2):
            for st in STATUS:
                for scope in SCOPES:
                    self.f2g(st, {"F2-first-band-scope": scope})
            self.f2g_independent_gaps()
            log(f"F2g: {len(self.records)} queries so far, {time.perf_counter() - t0:.1f}s")
        return list(self.records.values())


# --- the Lean theorems, each with the Z3 queries that state the same thing ---------------------------------
@dataclass
class Claim:
    theorem: str                  # the Lean name, e.g. LawsLean.F2.f2c_indivEmployment
    lean: str                     # what Lean found: "proved" | "refuted" | "checked within a bound" | "data"
    check: Callable[[Props], list[tuple[str, bool]]]   # (what was compared, agrees)
    note: str = ""
    checks: list = field(default_factory=list)


LEAN_STATUS = {"indivEmployment": "individual-employment", "indivOther": "individual-other",
               "indivExempt": "individual-exempt", "womanRem": "woman-remuneration", "womanMixed": "woman-mixed",
               "coupleEmployment": "couple-employment", "coupleExempt": "couple-exempt"}
SC = {"employmentOnly": {"F2-first-band-scope": "employment-only"}, "literalCliff": {"F2-first-band-scope": "literal-cliff"}}
STATED = {"g": False}             # Lean's carry choice 0: the fixed amounts are carried as stated
PRODUCED = {"g": True}            # carry choice 1: what clause (a) produced, other income filling the band first
PP = {"F2-surcharge": "percentage-points"}


def _is(rec: dict, want: str, field_: str = "result") -> tuple[str, bool]:
    return (f"{rec['id']} {rec['fy'] or ''} {rec['subject']} {_norm(rec['readings'])} {rec.get('gap') or ''}: "
            f"Z3 {rec.get(field_)} ({field_}), Lean {want}", rec.get(field_) == want)


def _point(desc: str, ok: bool) -> tuple[str, bool]:
    return (f"value: {desc}", ok)


def lean_claims() -> list[Claim]:
    C: list[Claim] = []

    def add(name, lean, check, note=""):
        C.append(Claim(name, lean, check, note))

    # F1 (LawsLean/F1/Props.lean); the splits s5_2, s6_2, s6a_2, s7_2 are the provisions
    F1N = "LawsLean.F1."
    prov = {"s5_2": "s5.2", "s6_2": "s6.2", "s6a_2": "s6a.2", "s7_2": "s7.2"}
    conv = {"lr": "largest-remainder", "hk": "holder-keeps"}
    add(F1N + "premises_pool", "proved", lambda P: [(f"premises of {r['id']} {r['subject']} {r['readings']}", r["premises"])
                                                    for r in P.records.values() if r["id"].startswith("F1")])
    add(F1N + "f1c_ratios", "data", lambda P: [_point(
        "the sharing percentages are s5.2 40/60, s6.2 70/15/15, s6a.2 60/40, s7.2 50/25/25",
        {p: [int(v * 100) for v in P.T1[p]["shares"].values()] for p in prov.values()} ==
        {"s5.2": [40, 60], "s6.2": [70, 15, 15], "s6a.2": [60, 40], "s7.2": [50, 25, 25]})])
    for c, cv in conv.items():
        for s, p in prov.items():
            add(f"{F1N}f1a_{c}_{s}", "proved", lambda P, p=p, cv=cv: [_is(P.f1("F1a", p, cv), "proved")])
    for c, ss in (("lr", prov), ("hk", ["s5_2", "s6a_2"])):
        for s in ss:
            p = prov[s]
            add(f"{F1N}f1c_{c}_{s}", "proved", lambda P, p=p, cv=conv[c]: [_is(P.f1("F1c", p, cv), "proved")])
            add(f"{F1N}f1b_{c}_{s}", "proved", lambda P, p=p, cv=conv[c]: [
                _is(P.f1("F1b-mono", p, cv), "proved"), _is(P.f1("F1b-nonneg", p, cv), "proved")])

    def f1_shares(P, p, conv, pool):
        out, _ = z3_f1.outcome({"provision": p, "pool": pool}, {"F1-round": conv}, P.T1)
        return out["shares"]

    for s, (p1, p2, fed1, fed2) in (("s6_2", (19, 20, 15, 14)), ("s7_2", (3, 4, 3, 2))):
        p = prov[s]
        add(f"{F1N}f1b_refuted_hk_{s}", "refuted", lambda P, p=p, a=(p1, p2, fed1, fed2): [
            _is(P.f1("F1b-mono", p, "holder-keeps"), "refuted"),
            _point(f"{p} holder-keeps: federation gets {a[2]} of {a[0]} and {a[3]} of {a[1]}",
                   f1_shares(P, p, "holder-keeps", a[0])["federation"] == a[2]
                   and f1_shares(P, p, "holder-keeps", a[1])["federation"] == a[3])])
        add(f"{F1N}f1c_refuted_hk_{s}", "refuted", lambda P, p=p, pool=p1: [
            _is(P.f1("F1c", p, "holder-keeps"), "refuted"),
            _point(f"{p} holder-keeps at pool {pool}: some share is a paisa or more from exact",
                   any(abs(F(v) - P.T1[p]["shares"][k] * pool) >= 1
                       for k, v in f1_shares(P, p, "holder-keeps", pool).items()))])
    add(F1N + "royalty_units_bounded", "checked within a bound",
        lambda P: [_is(P.units(ws), "proved") for ws in UNIT_WEIGHTS],
        "Lean checks amounts 0..400 by evaluation; Z3 proves every amount")

    # F2, FY 2082/83 (LawsLean/F2/Props.lean) and FY 2083/84 (PropsFY8384.lean)
    F2N = "LawsLean.F2."
    add(F2N + "premises_income", "proved", lambda P: [(f"premises of {r['id']} {r['fy']} {r['subject']}", r["premises"])
                                                      for r in P.records.values() if r["id"].startswith("F2")])
    for fy, sfx in ((FY0, ""), (FY1, "_8384")):
        lim = "39%" if fy == FY0 else "29%"
        add(f"{F2N}premises_exempt_exists{sfx}", "proved", lambda P, fy=fy: [
            ("premises with a first-band exemption", P.f2a(fy, "individual-exempt", {})["premises"])])
        add(f"{F2N}premises_woman_exists{sfx}", "proved", lambda P, fy=fy: [
            _is(P.f2f(fy, "individual", "whole-tax"), True, "rebate_applies")])
        add(f"{F2N}f2a_zero{sfx}", "proved", lambda P, fy=fy: [_is(P.f2a(fy, st, {}), "proved") for st in STATUS])
        for ln, st in LEAN_STATUS.items():
            add(f"{F2N}f2a_nonneg_{ln}{sfx}", "proved", lambda P, fy=fy, st=st: [_is(P.f2a(fy, st, {}), "proved")])
            add(f"{F2N}f2c_{ln}{sfx}", "proved", lambda P, fy=fy, st=st: [_is(P.f2c(fy, st, {}), "proved")])
            add(f"{F2N}f2d_{ln}{sfx}", "proved", lambda P, fy=fy, st=st: [_is(P.f2d(fy, st, {}), "proved")],
                f"top marginal rate {lim}")
        for ln in ("indivOther", "womanMixed"):
            for sn, rd in SC.items():
                gap = STATED if sn == "employmentOnly" else None
                add(f"{F2N}f2c_{ln}_{sn}{sfx}", "proved",
                    lambda P, fy=fy, st=LEAN_STATUS[ln], rd=rd, gap=gap: [_is(P.f2c(fy, st, rd, gap), "proved")])
        e = 50_000_000 if fy == FY0 else 100_000_000
        add(f"{F2N}f2d_refuted_literalCliff{sfx}", "refuted", lambda P, fy=fy, e=e: [
            _is(P.f2d(fy, "individual-other", SC["literalCliff"]), "refuted"),
            _point(f"all-other income, literal-cliff: tax rises by {frac_out(F(e // 100 * 1000 + 100, 1000))} paisa from {e} to {e + 1}",
                   P.tax_at(fy, "individual-other", SC["literalCliff"], e + 1) - P.tax_at(fy, "individual-other", SC["literalCliff"], e)
                   == F(e // 100 * 1000 + 100, 1000))])
        add(f"{F2N}f2d_refuted_employmentOnly{sfx}", "refuted", lambda P, fy=fy, e=e: [
            _is(P.f2d(fy, "individual-other", SC["employmentOnly"], STATED), "refuted"),
            _point(f"all-other income, employment-only, stated amounts carried: tax rises by "
                   f"{frac_out(F(e // 100 * 1000 + 100, 1000))} paisa from {e} to {e + 1}",
                   P.tax_at(fy, "individual-other", SC["employmentOnly"], e + 1, STATED)
                   - P.tax_at(fy, "individual-other", SC["employmentOnly"], e, STATED) == F(e // 100 * 1000 + 100, 1000))])
        add(f"{F2N}f2e_indiv{sfx}", "proved", lambda P, fy=fy: [_is(P.f2e(fy, "individual", "all-income"), "proved")])
        add(f"{F2N}f2e_couple{sfx}", "proved", lambda P, fy=fy: [_is(P.f2e(fy, "couple", "all-income"), "proved")])
        add(f"{F2N}f2f_applies_witness{sfx}", "proved", lambda P, fy=fy: [_point(
            "at Rs 10 lakh the woman's tax differs from the man's",
            P.tax_at(fy, "woman-remuneration", {}, 100_000_000) != P.tax_at(fy, "individual-employment", {}, 100_000_000))])
    add(F2N + "f2b_indiv", "proved", lambda P: [_is(P.f2b(FY0, "individual"), "proved")])
    add(F2N + "f2b_couple", "proved", lambda P: [_is(P.f2b(FY0, "couple"), "proved")])
    add(F2N + "f2b_8384", "proved", lambda P: [_is(P.f2b(FY1, "individual"), "proved")])
    add(F2N + "bands_ordered", "proved", lambda P: [_is(P.f2wf(FY0, s), "proved") for s in ("individual", "couple")])
    add(F2N + "bands_ordered_8384", "proved", lambda P: [_is(P.f2wf(FY1, s), "proved") for s in ("individual", "couple")])
    add(F2N + "f2c_indivEmployment_pp", "proved", lambda P: [_is(P.f2c(FY0, "individual-employment", PP), "proved")])
    add(F2N + "f2d_indivEmployment_pp", "proved", lambda P: [_is(P.f2d(FY0, "individual-employment", PP), "proved")],
        "top marginal rate 60%")
    add(F2N + "f2d_indivOther_employmentOnly_produced", "proved", lambda P: [
        _is(P.f2d(FY0, "individual-other", SC["employmentOnly"], PRODUCED), "proved")])
    add(F2N + "f2d_refuted_wholeDBand", "refuted", lambda P: [
        _is(P.f2d(FY0, "individual-employment", {"F2-surcharge-base": "whole-d-band"}), "refuted"),
        _point("whole-d-band: tax rises by 6000000.36 paisa from Rs 20 lakh to one paisa more",
               P.tax_at(FY0, "individual-employment", {"F2-surcharge-base": "whole-d-band"}, 200_000_001)
               - P.tax_at(FY0, "individual-employment", {"F2-surcharge-base": "whole-d-band"}, 200_000_000) == F(600000036, 100))])
    add(F2N + "f2c_refuted_tiersExclusive", "refuted", lambda P: [
        _is(P.f2c(FY0, "individual-employment", {"F2-surcharge-base": "tiers-exclusive"}), "refuted"),
        _point("tiers-exclusive: tax falls from Rs 50 lakh to one paisa more",
               P.tax_at(FY0, "individual-employment", {"F2-surcharge-base": "tiers-exclusive"}, 500_000_001)
               < P.tax_at(FY0, "individual-employment", {"F2-surcharge-base": "tiers-exclusive"}, 500_000_000))])
    add(F2N + "f2f_only_eligible", "proved", lambda P: [
        _is(P.f2f(fy, s, rb), "proved") for fy in sorted(P.T2) for s in ("individual", "couple") for rb in ("whole-tax", "exclude-1pct")])
    add(F2N + "premises_couple_exists_8384", "proved", lambda P: [
        ("premises for a couple, FY 2083/84", P.f2a(FY1, "couple-employment", {})["premises"])])
    add(F2N + "couple_eq_indiv_8384", "proved", lambda P: [_is(P.couple_eq(False), "proved")])
    add(F2N + "coupleExempt_eq_indivExempt_8384", "proved", lambda P: [_is(P.couple_eq(True), "proved")])
    for ln, st in LEAN_STATUS.items():
        edge = 60_000_000 if st.startswith("couple") else 50_000_000
        add(f"{F2N}f2g_zero_{ln}", "proved", lambda P, st=st, edge=edge: [
            _is(P.f2g(st, {}), "proved", "zero_below"),
            _point(f"{st}: first income with a difference is {edge + 1}", P.f2g(st, {})["first_nonzero_income"] == edge + 1)])
        add(f"{F2N}f2g_neg_{ln}", "proved", lambda P, st=st, edge=edge: [
            _is(P.f2g(st, {}), "proved", "negative_from"),
            _point(f"{st}: negative from {edge + 1}", P.f2g(st, {})["first_nonzero_income"] == edge + 1)])
    for ln in ("indivOther", "womanMixed"):
        for sn, rd in SC.items():
            gap = STATED if sn == "employmentOnly" else None
            add(f"{F2N}f2g_nonpos_{ln}_{sn}", "proved",
                lambda P, st=LEAN_STATUS[ln], rd=rd, gap=gap: [_is(P.f2g(st, rd, gap), "proved", "nonpositive")])
    add(F2N + "f2g_nonpos_indivEmployment_pp", "proved", lambda P: [_is(P.f2g("individual-employment", PP), "proved", "nonpositive")])
    add(F2N + "f2g_nonpos_coupleOneExempt", "proved", lambda P: [
        _is(P.f2g("couple-one-exempt", {}, {"theta": t}), "proved", "nonpositive") for t in (0, 1)],
        "Lean: either end of the apportionment gap (exempt or not), the same in both years")
    add(F2N + "f2g_never_more", "proved", lambda P: [_is(P.f2g(st, {}), "proved", "nonpositive") for st in LEAN_STATUS.values()])
    lean_yoy = {"individual-employment": [0, 0, -1800000000, -7500000000, -22500000000, -51000000000, -61000000000],
                "couple-employment": [0, 0, -900000000, -5600000000, -19600000000, -48100000000, -58100000000]}
    add(F2N + "f2g_worked_values", "proved", lambda P: [_point(
        f"{st}: FY 2083/84 minus FY 2082/83 at {YOY_INCOMES} = Lean's values / 1000",
        P.f2g(st, {}).get("worked_values") == {str(y): frac_out(F(v, 1000)) for y, v in zip(YOY_INCOMES, vs)})
        for st, vs in lean_yoy.items()])
    return C


def cross_check(P: Props, lean_theorems: list[str]) -> dict:
    """Run every claim; report differences, Lean theorems without a claim and claims without a theorem."""
    fiscal = [t for t in lean_theorems if t.startswith(("LawsLean.F1.", "LawsLean.F2."))]
    claims = lean_claims()
    out = {"claims": len(claims), "checks": 0, "agree": 0, "disagree": [], "no_claim": [], "no_theorem": []}
    named = {c.theorem for c in claims}
    out["no_claim"] = sorted(set(fiscal) - named)
    out["no_theorem"] = sorted(named - set(fiscal))
    for c in claims:
        try:
            results = c.check(P)
        except (KeyError, ValueError, AssertionError, RuntimeError) as exc:   # the data no longer has what Lean states
            results = [(f"could not be checked: {type(exc).__name__} {exc}", False)]
        for what, ok in results:
            out["checks"] += 1
            if ok:
                out["agree"] += 1
            else:
                out["disagree"].append({"theorem": c.theorem, "lean": c.lean, "check": what})
    return out


# --- every Z3 counterexample, answered as cases by both backends ------------------------------------------
def _f2_case(i: str, fy: str, st: str, y: int) -> dict:
    sch, ex, female, split = STATUS[st]
    oth = {"emp": 0, "oth": y, "mixed": min(y, MIXED_OTHER)}[split]
    return {"id": i, "fiscal_year": fy[2:], "input": {
        "status": st, "schedule": sch, "taxable_income": y, "employment_income": y - oth, "other_income": oth,
        "first_band_exempt": ex, "womens_rebate": female and oth == 0}}


def witness_cases(records: list[dict]) -> list[tuple[dict, dict, dict]]:
    """(record, case, readings) for every refuted query whose witness is an input of the case format."""
    out = []
    for r in records:
        w = r.get("witness")
        if r.get("result") != "refuted" or not isinstance(w, dict) or "kind" not in w:
            continue
        rd = dict(w["readings"])
        if w["kind"] in ("F2-point", "F2-pair"):
            for n, y in (("y", w.get("y")), ("y1", w.get("y1")), ("y2", w.get("y2"))):
                if y is not None:
                    out.append((r, _f2_case(f"{r['id']}-{n}", w["fy"], w["status"], y), rd))
        elif w["kind"] in ("F1", "F1-mono") and rd["F1-round"] != "D-act-silent":
            for n in ("pool", "pool1", "pool2"):
                if n in w:
                    out.append((r, {"id": f"{r['id']}-{n}", "input": {"provision": w["provision"], "pool": w[n]}}, rd))
        elif w["kind"] in ("F1-roy", "F1-roy-mono"):
            for n in ("pool", "pool1", "pool2"):
                if n in w:
                    out.append((r, {"id": f"{r['id']}-{n}", "input": {"provision": "s7.2", "pool": w[n],
                                    "affected_provinces": w["provinces"], "affected_locals": w["locals"]}}, rd))
    return out


def replay(P: Props, lean_answer: Callable | None) -> dict:
    """Answer every counterexample input with Z3 and (when given) Lean; the two must agree."""
    from app.rulesolve.z3_check import _same
    rows = witness_cases(list(P.records.values()))
    z = []
    for r, case, rd in rows:
        o, _ = (z3_f2.outcome(case, rd, P.T2) if "schedule" in case["input"] else z3_f1.outcome(case["input"], rd, P.T1))
        z.append(o)
    res = {"inputs": len(rows), "lean_compared": 0, "differ": []}
    if lean_answer is not None and rows:
        got = lean_answer([(None, {**case, "readings": [rd]}) for _, case, rd in rows])
        for (r, case, rd), zo, x in zip(rows, z, got):
            res["lean_compared"] += 1
            if not _same(x.outcome, zo):
                res["differ"].append({"query": r["key"], "case": case["id"], "input": case["input"], "readings": rd,
                                      "lean": x.outcome, "z3": zo})
    return res


def summary(records: list[dict]) -> dict:
    out = {}
    for r in records:
        s = out.setdefault(r["id"], {})
        s[r.get("result")] = s.get(r.get("result"), 0) + 1
    return out


FISCAL_THEOREM = re.compile(r"^LawsLean\.F[12]\.")
