"""F2: Income Tax Act 2058, Schedule 1 section 1, FY 2082/83 and FY 2083/84, as Z3 constraints.

Encoded from interpretation.md section 5 (fy2082-83:* and fy2083-84:*) and disputes F2-*.
The fiscal year selects the band table (TABLES) and the clause IDs; the rest of the encoding is shared.
FY 2083/84 (Finance Act 2083): one table for individuals and couples (sch1.1.2 deleted), clause (d)
has no upper edge, and clause (e) adds 2 percentage points on the excess over 40 lakh. The disputes
F2-surcharge and F2-surcharge-base name FY 2082/83 only; under FY 2083/84 those readings are ignored.
The statutory form is kept: each band clause states "tax = stated fixed amount + rate x excess",
with the fixed amounts as the Act states them, so property F2b can check them.

Readings (Python-level switches; one solver per combination):
  F2-first-band-scope   all-income (first alt., recommended) | employment-only | literal-cliff   [pending]
  F2-surcharge          pct-of-rate (signed) | percentage-points
  F2-surcharge-base     slice-wise (signed) | whole-d-band | tiers-exclusive
  F2-womens-rebate      whole-tax (signed) | exclude-1pct
  F2-1pct               rate-only (signed). The couple with one exempt spouse is a gap: the exempt
                        share theta of the couple's first band is a free variable in [0, 1].
Gaps the text leaves open are free variables; a case answer is "unsettled" with min/max when the
optimum differs over them.
Amounts are paisa. Income is an Int; tax is an exact Real (rational); no rounding (formula entry).
"""
from __future__ import annotations

from fractions import Fraction as F

import z3

from common import TrackedSolver

FY = "fy2082-83"
FY_NEW = "fy2083-84"
YEARS = [FY, FY_NEW]

DEFAULT_READINGS = {
    "F2-first-band-scope": "all-income",
    "F2-surcharge": "pct-of-rate",
    "F2-surcharge-base": "slice-wise",
    "F2-womens-rebate": "whole-tax",
    "F2-1pct": "rate-only",
}
ALTERNATIVES = {
    "F2-first-band-scope": ["all-income", "employment-only", "literal-cliff"],
    "F2-surcharge": ["pct-of-rate", "percentage-points"],
    "F2-surcharge-base": ["slice-wise", "whole-d-band", "tiers-exclusive"],
    "F2-womens-rebate": ["whole-tax", "exclude-1pct"],
    "F2-1pct": ["rate-only"],
}
PENDING = ["F2-first-band-scope"]

# ---------------------------------------------------------------------------------------------
# The schedule as the Act states it (FY 2082/83). Each number is traced to its clause.
# ---------------------------------------------------------------------------------------------
SCHEDULES = {
    # fy2082-83:sch1.1.1  (resident natural person, individual)
    "individual": {
        "clause": f"{FY}:sch1.1.1",
        # Each clause states its own edges; F2-wf checks that they meet.
        "a_hi": 50_000_000,     # sch1.1.1.a  "up to Rs 5,00,000" (inclusive)
        "b_lo": 50_000_000,     # sch1.1.1.b  "exceeds 5 lakh ...
        "b_hi": 70_000_000,     #              ... not exceeding 7 lakh"
        "c_lo": 70_000_000,     # sch1.1.1.c  "exceeds 7 lakh ...
        "c_hi": 100_000_000,    #              ... not exceeding 10 lakh"
        "d_lo": 100_000_000,    # sch1.1.1.d  "exceeds 10 lakh ...
        "d_hi": 200_000_000,    #              ... not exceeding 20 lakh"
        "e_lo": 200_000_000,    # sch1.1.1.e  "exceeds 20 lakh up to 50 lakh" (tier 1)
        "G": 500_000_000,       # sch1.1.1.e  "exceeds 50 lakh" (tier 2)
        "rate_a": F(1, 100),    # sch1.1.1.a  one percent
        "rate_b": F(1, 10),     # sch1.1.1.b  ten percent
        "rate_c": F(1, 5),      # sch1.1.1.c  twenty percent
        "rate_d": F(3, 10),     # sch1.1.1.d  thirty percent
        "fixed_b": 500_000,     # sch1.1.1.b  Rs 5,000 on the first 5 lakh "as per clause (a)"
        "fixed_c": 2_500_000,   # sch1.1.1.c  Rs 25,000 on the first 7 lakh "as per clause (b)"
        "fixed_d": 8_500_000,   # sch1.1.1.d  Rs 85,000 on the first 10 lakh "as per clause (c)"
        "sur1": F(1, 5),        # sch1.1.1.e  additional 20 percent (20 lakh to 50 lakh)
        "sur2": F(3, 10),       # sch1.1.1.e  additional 30 percent (above 50 lakh)
    },
    # fy2082-83:sch1.1.2  (couple that elected under s.50)
    "couple": {
        "clause": f"{FY}:sch1.1.2",
        "a_hi": 60_000_000,     # sch1.1.2.a  up to Rs 6 lakh
        "b_lo": 60_000_000,     # sch1.1.2.b  exceeds 6 lakh, up to 8 lakh
        "b_hi": 80_000_000,
        "c_lo": 80_000_000,     # sch1.1.2.c  exceeds 8 lakh, up to 11 lakh
        "c_hi": 110_000_000,
        "d_lo": 110_000_000,    # sch1.1.2.d  exceeds 11 lakh, up to 20 lakh
        "d_hi": 200_000_000,
        "e_lo": 200_000_000,    # sch1.1.2.e  exceeds 20 lakh up to 50 lakh
        "G": 500_000_000,       # sch1.1.2.e  above Rs 50 lakh
        "rate_a": F(1, 100),
        "rate_b": F(1, 10),
        "rate_c": F(1, 5),
        "rate_d": F(3, 10),
        "fixed_b": 600_000,     # sch1.1.2.b  Rs 6,000
        "fixed_c": 2_600_000,   # sch1.1.2.c  Rs 26,000
        "fixed_d": 8_600_000,   # sch1.1.2.d  Rs 86,000
        "sur1": F(1, 5),        # sch1.1.2.e
        "sur2": F(3, 10),       # sch1.1.2.e
    },
}
WOMENS_REBATE = F(1, 10)        # fy2082-83:sch1.1.11  ten percent rebate of the tax

# FY 2083/84: fy2083-84:sch1.1.1, "natural person or couple"; one table for both statuses.
# fy2083-84:sch1.1.2 (the couple table) is deleted by Finance Act 2083.
_TABLE_2083 = {
    "clause": f"{FY_NEW}:sch1.1.1",
    "a_hi": 100_000_000,    # sch1.1.1.a  "up to Rs 10 lakh" (दश) (inclusive)
    "b_lo": 100_000_000,    # sch1.1.1.b  "exceeds 10 lakh ...
    "b_hi": 150_000_000,    #              ... up to 15 lakh"
    "c_lo": 150_000_000,    # sch1.1.1.c  "exceeds 15 lakh ...
    "c_hi": 250_000_000,    #              ... up to 25 lakh"
    "d_lo": 250_000_000,    # sch1.1.1.d  "exceeds 25 lakh", no upper limit
    "d_hi": None,
    "e_lo": 400_000_000,    # sch1.1.1.e  "exceeds 40 lakh" (चालिस), on the excess
    "G": None,              #              (one tier only)
    "rate_a": F(1, 100),    # sch1.1.1.a  one percent
    "rate_b": F(1, 10),     # sch1.1.1.b  ten percent
    "rate_c": F(1, 5),      # sch1.1.1.c  twenty percent (बिस)
    "rate_d": F(27, 100),   # sch1.1.1.d  twenty-seven percent (सत्ताईस)
    "fixed_b": 1_000_000,   # sch1.1.1.b  Rs 10,000 on the first 10 lakh "as per clause (a)"
    "fixed_c": 6_000_000,   # sch1.1.1.c  Rs 60,000 on the first 15 lakh "as per clause (b)"
    "fixed_d": 26_000_000,  # sch1.1.1.d  Rs 2,60,000 on the first 25 lakh "as per clause (c)"
    "e_kind": "points-on-excess",
    "e_points": F(2, 100),  # sch1.1.1.e  clause (d) rate plus two percentage points (विन्दु)
}
SCHEDULES_2083 = {"individual": _TABLE_2083, "couple": _TABLE_2083}
WOMENS_REBATE_2083 = F(1, 10)   # fy2083-84:sch1.1.11  ten percent (दश), unchanged in substance
TABLES = {FY: SCHEDULES, FY_NEW: SCHEDULES_2083}
REBATES = {FY: WOMENS_REBATE, FY_NEW: WOMENS_REBATE_2083}


def Q(fr: F):
    return z3.RealVal(f"{fr.numerator}/{fr.denominator}")


def zmin(a, b):
    return z3.If(a <= b, a, b)


def zmax(a, b):
    return z3.If(a >= b, a, b)


def clamp(x, lo, hi):
    return zmin(zmax(x, lo), hi)


class Taxpayer:
    """Symbols for one taxpayer-year. `theta` and `g` are the gap variables."""

    def __init__(self, tag: str):
        self.tag = tag
        self.y = z3.Int(f"y_{tag}")               # taxable income, paisa
        self.emp = z3.Int(f"emp_{tag}")           # employment (remuneration) income in y
        self.oth = z3.Int(f"oth_{tag}")           # other income in y
        self.female = z3.Bool(f"female_{tag}")
        self.resident = z3.Bool(f"resident_{tag}")
        self.exempt = z3.Real(f"exempt_frac_{tag}")   # share of the first band exempt under the proviso
        self.theta = z3.Real(f"theta_{tag}")      # gap: exempt share for a couple with one exempt spouse
        self.g = z3.Bool(f"g_carry_{tag}")        # gap: employment-only, (b)-(d) carry what (a) produced
        self.sched = z3.Real(f"sched_tax_{tag}")  # tax under the band table
        self.a_part = z3.Real(f"a_part_{tag}")    # tax under clause (a) on this income
        self.d_tax = z3.Real(f"d_tax_{tag}")      # FY 2083/84: tax under clause (d), before (e)
        self.final = z3.Real(f"tax_{tag}")        # tax after the women's rebate


def encode(ts: TrackedSolver, tp: Taxpayer, schedule: str, exempt_kind: str, readings: dict,
           sched_data: dict | None = None, track_prefix: str = "", fy: str = FY):
    """Add the rules of fiscal year `fy` for taxpayer `tp` under `readings` to `ts`.

    schedule: the taxpayer's status, "individual" | "couple" (it picks the table in FY 2082/83 only)
    exempt_kind: "none" | "all" | "one spouse"  (first-band proviso status)
    """
    S = dict(TABLES[fy][schedule] if sched_data is None else sched_data)
    c = S["clause"]
    r = {**DEFAULT_READINGS, **readings}
    scope = r["F2-first-band-scope"]
    y, emp, oth = tp.y, tp.emp, tp.oth
    yR, othR = z3.ToReal(y), z3.ToReal(oth)
    E = z3.RealVal(S["a_hi"])            # upper edge of band (a), as clause (a) states it
    Bl, Bh, Cl, Ch, Dl, Dh, El, G = (None if S[k] is None else z3.RealVal(S[k]) for k in
                                     ("b_lo", "b_hi", "c_lo", "c_hi", "d_lo", "d_hi", "e_lo", "G"))
    ra, rb, rc, rd = (Q(S[k]) for k in ("rate_a", "rate_b", "rate_c", "rate_d"))
    fb, fc, fd = (z3.RealVal(S[k]) for k in ("fixed_b", "fixed_c", "fixed_d"))

    # Inputs are well formed: income is non-negative and splits into employment + other.
    ts.fact(z3.And(y >= 0, emp >= 0, oth >= 0, y == emp + oth))
    ts.fact(z3.And(tp.theta >= 0, tp.theta <= 1))

    # --- fy2082-83:sch1.1.1.a.proviso1 / sch1.1.2.a.proviso1: who is first-band exempt -------
    # rate-only: the 1% is not levied for exempt persons/incomes; band edges stay. Person-level
    # categories are disjunctive. For a couple with one qualifying spouse the apportionment is a
    # gap (dispute F2-1pct): exempt share theta in [0,1] is left free.
    prov = f"{c}.a.proviso1"
    if exempt_kind == "none":
        ts.rule(prov, tp.exempt == 0)
    elif exempt_kind == "all":
        ts.rule(prov, tp.exempt == 1)
    elif exempt_kind == "one spouse":
        ts.rule(prov, tp.exempt == tp.theta)
    else:
        raise ValueError(exempt_kind)

    first_slice = zmin(yR, E)                       # income falling in band (a)
    # Other income sits at the bottom of the first band (case convention: "the first Rs 1 lakh is
    # other income"), so the employment part of band (a) is what is left above it.
    oth_in_band = zmin(othR, first_slice)
    emp_in_band = first_slice - oth_in_band

    # --- band (a): fy2082-83:sch1.1.1.a / sch1.1.2.a ------------------------------------------
    if scope == "all-income":
        liable_in_band = first_slice
    elif scope == "employment-only":
        liable_in_band = emp_in_band
    elif scope == "literal-cliff":
        # (a) applies only to an all-employment income at or below the edge
        liable_in_band = z3.If(oth == 0, first_slice, z3.RealVal(0))
    else:
        raise ValueError(scope)
    ts.rule(f"{c}.a", tp.a_part == ra * liable_in_band * (1 - tp.exempt))

    # Amount carried into (b)-(d) "as per clause (a)": the stated fixed amount, less the 1% the
    # proviso removes (rate-only, carried through), and under employment-only, possibly less the
    # 1% on non-employment income in the first band (gap g: "whatever (a) produced" vs the stated
    # amount).
    exempt_saving = ra * E * tp.exempt
    if scope == "employment-only":
        scope_saving = z3.If(tp.g, ra * zmin(othR, E) * (1 - tp.exempt), z3.RealVal(0))
    else:
        scope_saving = z3.RealVal(0)
        ts.fact(tp.g == False)  # noqa: E712  (the gap does not exist under this reading)
    carry = exempt_saving + scope_saving

    in_a = yR <= E
    in_b = z3.And(yR > Bl, yR <= Bh)
    in_c = z3.And(yR > Cl, yR <= Ch)
    in_e = yR > El
    # FY 2083/84 (d) has no upper edge; (e) adds to it above El, so the band formula is (d) up to El
    in_d = z3.And(yR > Dl, yR <= Dh) if Dh is not None else z3.And(yR > Dl, z3.Not(in_e))
    tp.guards = {"a": in_a, "b": in_b, "c": in_c, "d": in_d, "e": in_e}

    ts.rule(f"{c}.a", z3.Implies(in_a, tp.sched == tp.a_part))
    # band (b): fixed_b on the first E "as per clause (a)" + rate_b on the excess over E
    ts.rule(f"{c}.b", z3.Implies(in_b, tp.sched == fb - carry + rb * (yR - Bl)))
    # band (c): fixed_c on the first B "as per clause (b)" + rate_c on the excess over B
    ts.rule(f"{c}.c", z3.Implies(in_c, tp.sched == fc - carry + rc * (yR - Cl)))
    # band (d): fixed_d on the first C "as per clause (c)" + rate_d on the excess over C
    if S.get("e_kind") == "points-on-excess":
        # fy2083-84:sch1.1.1.d applies to all income above Dl; sch1.1.1.e adds "the clause (d) rate
        # plus two percentage points" on the excess over El ("बढी भए जति"), i.e. e_points on (y - El).
        ts.rule(f"{c}.d", z3.Implies(yR > Dl, tp.d_tax == fd - carry + rd * (yR - Dl)))
        ts.rule(f"{c}.d", z3.Implies(in_d, tp.sched == tp.d_tax))
        ts.rule(f"{c}.e", z3.Implies(in_e, tp.sched == tp.d_tax + Q(S["e_points"]) * (yR - El)))
        return _rebate(ts, tp, schedule, r, in_a, liable_in_band, ra, fy)
    ts.rule(f"{c}.d", z3.Implies(in_d, tp.sched == fd - carry + rd * (yR - Dl)))

    # band (e): additional tax on the rate of clause (d)
    if r["F2-surcharge"] == "pct-of-rate":
        m1, m2 = rd * Q(S["sur1"]), rd * Q(S["sur2"])        # 6 and 9 points: 36% and 39%
    else:  # percentage-points
        m1, m2 = Q(S["sur1"]), Q(S["sur2"])                  # 20 and 30 points: 50% and 60%
    base_e = fd - carry + rd * (yR - Dl)                      # clause (d) continued above D
    base_rule = r["F2-surcharge-base"]
    if base_rule == "slice-wise":
        extra = m1 * (zmin(yR, G) - El) + m2 * zmax(yR - G, 0)
    elif base_rule == "whole-d-band":
        # passing 20 lakh also raises the rate on the clause (d) slice (d_lo, d_hi]
        extra = m1 * (zmin(yR, G) - El) + m2 * zmax(yR - G, 0) + m1 * (Dh - Dl)
    elif base_rule == "tiers-exclusive":
        # tier 1 applies only while income is at most 50 lakh
        extra = z3.If(yR <= G, m1 * (yR - El), m2 * (yR - G))
    else:
        raise ValueError(base_rule)
    ts.rule(f"{c}.e", z3.Implies(in_e, tp.sched == base_e + extra))
    return _rebate(ts, tp, schedule, r, in_a, liable_in_band, ra, fy)


def _rebate(ts, tp, schedule, r, in_a, liable_in_band, ra, fy):
    # --- fy2082-83:sch1.1.11 / fy2083-84:sch1.1.11: women's rebate ---------------------------
    # Resident woman whose only income is remuneration; individual status only; 10% of the tax.
    eligible = z3.And(tp.female, tp.resident, tp.oth == 0, z3.BoolVal(schedule == "individual"))
    if r["F2-womens-rebate"] == "whole-tax":
        rebate = Q(REBATES[fy]) * tp.sched
    else:  # exclude-1pct: the rebate does not reduce the band (a) 1%
        rebate = Q(REBATES[fy]) * (tp.sched - z3.If(in_a, tp.a_part, ra * liable_in_band * (1 - tp.exempt)))
    ts.rule(f"{fy}:sch1.1.11", tp.final == z3.If(eligible, tp.sched - rebate, tp.sched))
    return eligible


# Status table: how the cases set the other inputs for each status (BRIEF phase 1, step 3).
STATUS = {
    "individual-employment": dict(schedule="individual", exempt="none", female=False, split="emp"),
    "individual-other": dict(schedule="individual", exempt="none", female=False, split="oth"),
    "individual-exempt": dict(schedule="individual", exempt="all", female=False, split="emp"),
    "woman-remuneration": dict(schedule="individual", exempt="none", female=True, split="emp"),
    "woman-mixed": dict(schedule="individual", exempt="none", female=True, split="mixed"),
    "couple-employment": dict(schedule="couple", exempt="none", female=False, split="emp"),
    "couple-exempt": dict(schedule="couple", exempt="all", female=False, split="emp"),
    "couple-one-exempt": dict(schedule="couple", exempt="one spouse", female=False, split="emp"),
}


def split_facts(tp: Taxpayer, split: str):
    """Income split as a function of y, per status (as the cases set it)."""
    if split == "emp":
        return tp.oth == 0
    if split == "oth":
        return tp.emp == 0
    if split == "mixed":  # the first Rs 1 lakh (10,000,000 paisa) is other income
        return tp.oth == z3.If(tp.y <= 10_000_000, tp.y, 10_000_000)
    raise ValueError(split)


EXEMPT_MAP = {"none": "none", "all": "all", "one spouse": "one spouse"}
