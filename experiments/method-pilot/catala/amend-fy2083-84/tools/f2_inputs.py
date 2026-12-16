"""Build inputs for the F2 Catala scope (plumbing, not law)."""

import itertools

PENDING_F2 = {
    # pending dispute -> its alternatives, first one first (interpretation.md §1)
    "F2-first-band-scope": ["all-income", "employment-only", "literal-cliff"],
}
SIGNED_F2 = {
    "F2-surcharge": "pct-of-rate",
    "F2-surcharge-base": "slice-wise",
}
READING_ENUM = {
    "F2-first-band-scope": ("first_band_scope", {
        "all-income": "AllIncome", "employment-only": "EmploymentOnly",
        "literal-cliff": "LiteralCliff"}),
    "F2-surcharge": ("surcharge", {
        "pct-of-rate": "PctOfRate", "percentage-points": "PercentagePoints"}),
    "F2-surcharge-base": ("surcharge_base", {
        "slice-wise": "SliceWise", "whole-d-band": "WholeDBand",
        "tiers-exclusive": "TiersExclusive"}),
}


def person(woman=False, exempt=False):
    return {
        "is_resident": True,
        "is_woman": woman,
        "registered_sole_proprietorship_firm": False,
        "income_is_pension": False,
        "contributes_to_pension_fund_or_ssf": exempt,
    }


def readings_json(readings):
    full = {k: v[0] for k, v in PENDING_F2.items()}
    full.update(SIGNED_F2)
    full.update(readings)
    out = {}
    for k, v in full.items():
        field, enum = READING_ENUM[k]
        out[field] = enum[v]
    return out


def reading_completions(readings):
    """All settings of the pending readings an entry leaves unspecified."""
    free = [k for k in PENDING_F2 if k not in readings]
    for combo in itertools.product(*(PENDING_F2[k] for k in free)):
        r = dict(readings)
        r.update(zip(free, combo))
        yield r


def query_from_case(inp, status, readings, year="2082-83"):
    from catala_run import YEAR_ENUM
    woman = status.startswith("woman-")
    fbe = inp["first_band_exempt"]
    schedule = "Couple" if inp["schedule"] == "couple" else "Individual"
    return {
        "fiscal_year": YEAR_ENUM[year],
        "schedule": schedule,
        "taxable_income": inp["taxable_income"],
        "employment_income": inp["employment_income"],
        "other_income": inp["other_income"],
        "taxpayer": person(woman=woman, exempt=fbe in ("all", "one spouse")),
        "spouse": person(exempt=fbe == "all"),
        "readings": readings_json(readings),
    }


def query_for_status(status, y, readings=None, year="2082-83"):
    """Inputs set as the brief says the cases set them for each status."""
    readings = readings or {}
    emp, oth = y, 0
    if status == "individual-other":
        emp, oth = 0, y
    elif status == "woman-mixed":
        oth = min(y, 10_000_000)
        emp = y - oth
    fbe = {"individual-exempt": "all", "couple-exempt": "all",
           "couple-one-exempt": "one spouse"}.get(status, "none")
    sched = "couple" if status.startswith("couple-") else "individual"
    inp = {"schedule": sched, "taxable_income": y, "employment_income": emp,
           "other_income": oth, "first_band_exempt": fbe}
    return query_from_case(inp, status, readings, year)


def outcome_from_answer(ans):
    from catala_run import fmt, frac
    if "Settled" in ans:
        return {"tax": fmt(frac(ans["Settled"]))}
    r = ans["Unsettled"]
    return {"unsettled": {"min": fmt(frac(r["low"])), "max": fmt(frac(r["high"]))}}
