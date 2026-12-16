"""Slice F2 in Z3: Income Tax Act 2058, Schedule 1 section 1, FY 2082/83 and FY 2083/84.

Ported from the method pilot's Z3 arm (experiments/method-pilot/z3/amend-fy2083-84/src/f2_model.py
and f2_cases.py). The band tables (edges, rates, fixed amounts, clause (e) thresholds and rates) are
read from data/rules/np/f2/<fy>/*.rule, the same facts the Lean data is generated from. Each band's
lower edge is the upper edge of the band before it, as the Act's "exceeds ... not exceeding ..."
wording states. The first-band proviso and the women's rebate are hand-written, as in Lean.

Readings (one solver per combination):
  F2-first-band-scope   all-income (recommended) | employment-only | literal-cliff      [pending]
  F2-surcharge          pct-of-rate (signed) | percentage-points       (FY 2082/83 only)
  F2-surcharge-base     slice-wise (signed) | whole-d-band | tiers-exclusive   (FY 2082/83 only)
  F2-womens-rebate      whole-tax (signed) | exclude-1pct
  F2-1pct               rate-only (signed); for a couple with one exempt spouse the exempt share
                        theta of the first band is a gap, a free variable in [0, 1].
Gaps are free variables; a case answer is "unsettled" with min and max when the tax differs over them.
Amounts are paisa; income is an Int, the tax an exact Real; no rounding.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

import z3

from app.rulesolve.lean_gen import RULES_F2, facts
from app.rulesolve.z3_common import Q, TrackedSolver, frac_out, z3_to_fraction

DEFAULT_READINGS = {"F2-first-band-scope": "all-income", "F2-surcharge": "pct-of-rate",
                    "F2-surcharge-base": "slice-wise", "F2-womens-rebate": "whole-tax", "F2-1pct": "rate-only"}
ALTERNATIVES = {"F2-first-band-scope": ["all-income", "employment-only", "literal-cliff"],
                "F2-surcharge": ["pct-of-rate", "percentage-points"],
                "F2-surcharge-base": ["slice-wise", "whole-d-band", "tiers-exclusive"],
                "F2-womens-rebate": ["whole-tax", "exclude-1pct"], "F2-1pct": ["rate-only"]}
WOMENS_REBATE = F(1, 10)       # sch1.1.11, both years: ten percent of the tax (hand-written; no .rule yet)
SURCHARGE = {"pct-of-rate": "pct_of_rate", "percentage-points": "percentage_points"}


def tables(directory: Path = RULES_F2) -> dict:
    """{fy: {schedule: table}} in paisa and exact rates. FY 2083/84 has one table for both statuses."""
    raw, clause, ids = defaultdict(dict), {}, defaultdict(set)
    for rf, a in facts(directory):
        fy, sch, *rest = [x.name for x in a.args]
        key = (fy.replace("_", "-"), sch)
        raw[key][(a.predicate, *rest[:-1])] = int(rest[-1])
        clause[key] = f"{key[0]}:" + rf.header["source"]["clause"].rsplit(".", 1)[0]
        ids[key].add(rf.header["id"])
    out = defaultdict(dict)
    for key, f in raw.items():
        def rate(b): return F(f[("rate", b)], 100)
        tier2 = ("surcharge_above", "tier2") in f
        t = {"clause": clause[key], "rules": ids[key],
             "a_hi": f[("band_to", "a")] * 100, "b_hi": f[("band_to", "b")] * 100, "c_hi": f[("band_to", "c")] * 100,
             "d_hi": f[("band_to", "d")] * 100 if ("band_to", "d") in f else None,
             "e_lo": f[("surcharge_above", "tier1")] * 100,
             "G": f[("surcharge_above", "tier2")] * 100 if tier2 else None,
             "rate_a": rate("a"), "rate_b": rate("b"), "rate_c": rate("c"), "rate_d": rate("d"),
             "fixed_b": f[("fixed", "b")] * 100, "fixed_c": f[("fixed", "c")] * 100, "fixed_d": f[("fixed", "d")] * 100,
             "from_a": f[("from_band_a",)] * 100,
             # clause (e): the extra marginal rate over clause (d)'s, per tier and reading of F2-surcharge
             "extra": {(tier, rd): F(f[("surcharge_rate", tier, rd)], 100) - rate("d")
                       for tier in (("tier1", "tier2") if tier2 else ("tier1",))
                       for rd in SURCHARGE.values()}}
        out[key[0]][key[1]] = t
    for fy, ts in out.items():
        ts.setdefault("couple", ts["individual"])
    return dict(out)


def zmin(a, b):
    return z3.If(a <= b, a, b)


def zmax(a, b):
    return z3.If(a >= b, a, b)


class Taxpayer:
    """Symbols for one taxpayer-year. `theta` and `g` are the gap variables."""

    def __init__(self, tag: str):
        self.y = z3.Int(f"y_{tag}")               # taxable income, paisa
        self.emp = z3.Int(f"emp_{tag}")           # employment (remuneration) income in y
        self.oth = z3.Int(f"oth_{tag}")           # other income in y
        self.female = z3.Bool(f"female_{tag}")
        self.resident = z3.Bool(f"resident_{tag}")
        self.theta = z3.Real(f"theta_{tag}")      # gap: exempt share for a couple with one exempt spouse
        self.g = z3.Bool(f"g_carry_{tag}")        # gap: employment-only, (b)-(d) carry what (a) produced
        self.exempt = z3.Real(f"exempt_frac_{tag}")
        self.a_part = z3.Real(f"a_part_{tag}")    # tax under clause (a) on this income
        self.d_tax = z3.Real(f"d_tax_{tag}")      # clause (d) continued above its edge, before (e)
        self.sched = z3.Real(f"sched_tax_{tag}")  # tax under the band table
        self.final = z3.Real(f"tax_{tag}")        # tax after the women's rebate

    @property
    def inputs(self):
        return [self.y, self.emp, self.oth, self.female, self.resident, self.theta, self.g]

    @property
    def outputs(self):
        return [self.exempt, self.a_part, self.d_tax, self.sched, self.final]


def encode(ts: TrackedSolver, tp: Taxpayer, S: dict, schedule: str, exempt_kind: str, readings: dict, fy: str):
    """Add the rules of table `S` (fiscal year `fy`) for taxpayer `tp` under `readings` to `ts`.
    schedule: "individual" | "couple"; exempt_kind: "none" | "all" | "one spouse" (first-band proviso)."""
    c = S["clause"]
    r = {**DEFAULT_READINGS, **readings}
    scope = r["F2-first-band-scope"]
    y, oth = tp.y, tp.oth
    yR, othR = z3.ToReal(y), z3.ToReal(oth)
    E, Bh, Ch, El = (z3.RealVal(S[k]) for k in ("a_hi", "b_hi", "c_hi", "e_lo"))
    Dh = None if S["d_hi"] is None else z3.RealVal(S["d_hi"])
    G = None if S["G"] is None else z3.RealVal(S["G"])
    ra, rb, rc, rd = (Q(S[k]) for k in ("rate_a", "rate_b", "rate_c", "rate_d"))
    fb, fc, fd = (z3.RealVal(S[k]) for k in ("fixed_b", "fixed_c", "fixed_d"))

    ts.fact(z3.And(y >= 0, tp.emp >= 0, oth >= 0, y == tp.emp + oth))   # well-formed inputs
    ts.fact(z3.And(tp.theta >= 0, tp.theta <= 1))

    # first-band proviso (rate-only): the 1% is not levied for exempt persons; band edges stay
    prov = f"{c}.a.proviso1"
    ts.rule(prov, tp.exempt == {"none": z3.RealVal(0), "all": z3.RealVal(1), "one spouse": tp.theta}[exempt_kind])

    first_slice = zmin(yR, E)
    oth_in_band = zmin(othR, first_slice)       # other income sits at the bottom of band (a)
    if scope == "all-income":
        liable = first_slice
    elif scope == "employment-only":
        liable = first_slice - oth_in_band
    elif scope == "literal-cliff":                # (a) applies only to an all-employment income
        liable = z3.If(oth == 0, first_slice, z3.RealVal(0))
    else:
        raise ValueError(scope)
    ts.rule(f"{c}.a", tp.a_part == ra * liable * (1 - tp.exempt))

    # carried into (b)-(d) "as per clause (a)": the stated amount less what the proviso removes, and
    # under employment-only possibly less the 1% on other income in band (a) (gap g)
    carry = z3.RealVal(S["from_a"]) * tp.exempt
    if scope == "employment-only":
        carry = carry + z3.If(tp.g, ra * zmin(othR, E) * (1 - tp.exempt), z3.RealVal(0))
    else:
        ts.fact(tp.g == False)  # noqa: E712  (the gap does not exist under this reading)

    in_a = yR <= E
    in_b = z3.And(yR > E, yR <= Bh)
    in_c = z3.And(yR > Bh, yR <= Ch)
    in_e = yR > El
    in_d = z3.And(yR > Ch, yR <= Dh) if Dh is not None else z3.And(yR > Ch, z3.Not(in_e))
    tp.guards = {"a": in_a, "b": in_b, "c": in_c, "d": in_d, "e": in_e}    # for property F2-wf
    ts.rule(f"{c}.a", z3.Implies(in_a, tp.sched == tp.a_part))
    ts.rule(f"{c}.b", z3.Implies(in_b, tp.sched == fb - carry + rb * (yR - E)))
    ts.rule(f"{c}.c", z3.Implies(in_c, tp.sched == fc - carry + rc * (yR - Bh)))
    ts.rule(f"{c}.d", z3.Implies(yR > Ch, tp.d_tax == fd - carry + rd * (yR - Ch)))
    ts.rule(f"{c}.d", z3.Implies(in_d, tp.sched == tp.d_tax))

    # clause (e): extra marginal rate over clause (d)'s above El (and above G in the second tier)
    sur = SURCHARGE[r["F2-surcharge"]]
    m1 = Q(S["extra"][("tier1", sur)])
    if G is None:                                 # FY 2083/84: one tier, on the excess over El
        extra = m1 * (yR - El)
    else:
        m2 = Q(S["extra"][("tier2", sur)])
        base = r["F2-surcharge-base"]
        if base == "slice-wise":
            extra = m1 * (zmin(yR, G) - El) + m2 * zmax(yR - G, 0)
        elif base == "whole-d-band":              # passing El also raises the rate on the (d) slice
            extra = m1 * (zmin(yR, G) - El) + m2 * zmax(yR - G, 0) + m1 * (Dh - Ch)
        elif base == "tiers-exclusive":           # tier 1 applies only up to G
            extra = z3.If(yR <= G, m1 * (yR - El), m2 * (yR - G))
        else:
            raise ValueError(base)
    ts.rule(f"{c}.e", z3.Implies(in_e, tp.sched == tp.d_tax + extra))

    # sch1.1.11 women's rebate: resident woman, remuneration only, individual status; 10% of the tax
    eligible = z3.And(tp.female, tp.resident, oth == 0, z3.BoolVal(schedule == "individual"))
    if r["F2-womens-rebate"] == "whole-tax":
        rebate = Q(WOMENS_REBATE) * tp.sched
    else:                                         # exclude-1pct: the rebate does not reduce the 1%
        rebate = Q(WOMENS_REBATE) * (tp.sched - tp.a_part)
    ts.rule(f"{fy}:sch1.1.11", tp.final == z3.If(eligible, tp.sched - rebate, tp.sched))


def fiscal_year(case: dict) -> str:
    return "fy" + case.get("fiscal_year", "2082-83")


def _encode_case(ts: TrackedSolver, case: dict, readings: dict, T: dict) -> Taxpayer:
    inp, fy = case["input"], fiscal_year(case)
    tp = Taxpayer("c")
    encode(ts, tp, T[fy][inp["schedule"]], inp["schedule"], inp["first_band_exempt"], readings, fy)
    ts.fact(z3.And(tp.y == inp["taxable_income"], tp.emp == inp["employment_income"],
                   tp.oth == inp["other_income"], tp.female == bool(inp["womens_rebate"]), tp.resident))
    return tp


def tax_range(case: dict, readings: dict, T: dict):
    """(min, max) of the final tax as Fractions over the gap variables, for one concrete input;
    None when the rules give this input no tax at all."""
    res = []
    for sense in ("min", "max"):
        ts = TrackedSolver("opt")
        tp = _encode_case(ts, case, readings, T)
        (ts.s.minimize if sense == "min" else ts.s.maximize)(tp.final)
        r = ts.check()
        if r == z3.unsat:
            return None
        if r != z3.sat:
            raise RuntimeError(f"{r} for {case['id']} {readings}")
        res.append(z3_to_fraction(ts.s.model().eval(tp.final, model_completion=True)))
    return res[0], res[1]


def outcome(case: dict, readings: dict, T: dict) -> tuple[dict, str]:
    rng = tax_range(case, readings, T)
    if rng is None:
        ts = TrackedSolver()
        _encode_case(ts, case, readings, T)
        ts.check()
        core = ts.minimal_core()
        return {"unsupported": f"the rules give no tax for this input; they contradict: {core}"}, f"unsat core {core}"
    lo, hi = rng
    note = f"{fiscal_year(case)} table; min and max of the tax over the gap variables"
    if lo == hi:
        return {"tax": frac_out(lo)}, note
    return {"unsettled": {"min": frac_out(lo), "max": frac_out(hi)}}, note
