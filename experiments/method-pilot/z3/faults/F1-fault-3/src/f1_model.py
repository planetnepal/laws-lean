"""F1: Intergovernmental Fiscal Arrangement Act 2074, revenue sharing, as Z3 integer constraints.

Encoded from interpretation.md section 4 and disputes F1-*.
Shares are integer paisa; the Act states only exact rational percentages (F1-round, pending), so the
conversion to paisa is a switchable convention:
  largest-remainder  floor every exact share, give leftover paisa one each to the largest fractional
                     parts, tie-break in listed order (federation, province, local; then units in
                     listed order). Where the Act divides again (s7 units), round at each division.
  holder-keeps       floor every share transferred out; the holder keeps the remainder
                     (GoN in s6/s7, the province in s6a, the collecting municipality in s5.2).
  D-act-silent       the admissible class: conserve the pool, every share >= 0, every share less
                     than one paisa from its exact value. Not a function; used for properties.
  drop-remainder     only for seeded fault F1-fault-3 (floor everything, leftover to nobody).
"""
from __future__ import annotations

from fractions import Fraction as F
from math import lcm

import z3

from common import TrackedSolver

ROUNDINGS = ["largest-remainder", "holder-keeps"]          # the test conventions (F1-round)
PENDING = ["F1-round", "F1-dcc"]
DEFAULT_READINGS = {"F1-round": "largest-remainder", "F1-dcc": "not-recipient",
                    "F1-vehicle-proviso": "local-keeps-all", "F1-affected": "proportional-by-commission-measure"}

# Provision table: recipients in tie-break order, exact shares, and the holder of the money.
PROVISIONS = {
    # s5.2: of house/land registration fee, entertainment tax and advertisement tax collected by a
    # municipality, 60% to its local consolidated fund and 40% to the provincial consolidated fund.
    "s5.2": {"shares": {"province": F(2, 5), "local": F(3, 5)}, "holder": "local",
             "clause": "s5.2"},
    # s6.2: federal divisible fund (VAT + domestic excise, s6.1): 70% GoN, 15% provinces, 15% locals.
    "s6.2": {"shares": {"federation": F(7, 10), "province": F(3, 20), "local": F(3, 20)},
             "holder": "federation", "clause": "s6.2"},
    # s6a.2: vehicle tax levied and collected by the province (s6a.1): 60% province, 40% locals.
    "s6a.2": {"shares": {"province": F(3, 5), "local": F(2, 5)}, "holder": "province",
              "clause": "s6a.2"},
    # s7.2 with sch4.1-sch4.5: royalty, 50% GoN, 25% concerned provinces, 25% concerned locals.
    "s7.2": {"shares": {"federation": F(1, 2), "province": F(1, 4), "local": F(1, 4)},
             "holder": "federation", "clause": "sch4"},
}
# s5.1.a.proviso1: vehicle tax on tanga/rickshaw/auto-/e-rickshaw, set and collected by the
# municipality. s6a.1 pools only tax "levied and collected by the province", so under
# F1-vehicle-proviso = local-keeps-all no sharing rule applies and the municipality keeps it (s26).
VEHICLE_PROVISO = {
    "local-keeps-all": {"shares": {"province": F(0), "local": F(1)}, "holder": "local",
                        "clause": "s5.1.a.proviso1"},
    "shared-via-s6a": None,  # resolved to PROVISIONS["s6a.2"]
}


def allocate(ts: TrackedSolver, clause: str, pool, shares: dict, holder: str | None,
             rounding: str, tag: str):
    """Constrain integer shares of `pool` (Int term) by the `shares` ratios under `rounding`.

    Returns {recipient: Int}. Recipients are in tie-break order (dict order).
    """
    if rounding in ("largest-remainder", "holder-keeps"):
        rounding = "drop-remainder"  # FAULT: every share rounded down, leftover to nobody
    names = list(shares)
    d = lcm(*[s.denominator for s in shares.values()]) if shares else 1
    n = {k: shares[k].numerator * (d // shares[k].denominator) for k in names}
    out = {k: z3.Int(f"share_{tag}_{k}") for k in names}
    fl = {k: z3.Int(f"floor_{tag}_{k}") for k in names}
    ts.fact(pool >= 0)
    if not names:
        # No recipient for this money: the rule would have to put the pool somewhere.
        ts.rule(f"{clause}:conserve", pool == 0)
        return out
    # The exact share is n_k/d * pool; floor_k = floor(exact share).
    for k in names:
        ts.rule(f"{clause}:floor", z3.And(d * fl[k] <= n[k] * pool, n[k] * pool < d * fl[k] + d))
    if rounding == "largest-remainder":
        b = {k: z3.Int(f"bonus_{tag}_{k}") for k in names}
        rem = {k: n[k] * pool - d * fl[k] for k in names}
        conv = f"F1-round=largest-remainder@{clause}"
        for k in names:
            ts.rule(conv, z3.And(b[k] >= 0, b[k] <= 1, out[k] == fl[k] + b[k]))
        ts.rule(conv, z3.Sum([b[k] for k in names]) == pool - z3.Sum([fl[k] for k in names]))
        for i, ki in enumerate(names):
            for j, kj in enumerate(names):
                if ki == kj:
                    continue
                # kj got a paisa and ki did not -> kj's remainder is larger, or equal and kj first
                better = z3.Or(rem[kj] > rem[ki], z3.And(rem[kj] == rem[ki], j < i)) if j < i \
                    else rem[kj] > rem[ki]
                ts.rule(conv, z3.Implies(z3.And(b[kj] == 1, b[ki] == 0), better))
    elif rounding == "holder-keeps":
        conv = f"F1-round=holder-keeps@{clause}"
        for k in names:
            if k != holder:
                ts.rule(conv, out[k] == fl[k])
        if holder in names:
            ts.rule(conv, out[holder] == pool - z3.Sum([out[k] for k in names if k != holder]))
    elif rounding == "D-act-silent":
        conv = f"F1-round=D@{clause}"
        ts.rule(conv, z3.Sum([out[k] for k in names]) == pool)
        for k in names:
            ts.rule(conv, z3.And(out[k] >= 0, d * out[k] - n[k] * pool < d, n[k] * pool - d * out[k] < d))
    elif rounding == "drop-remainder":
        conv = f"F1-round=drop-remainder@{clause}"
        for k in names:
            ts.rule(conv, out[k] == fl[k])
    else:
        raise ValueError(rounding)
    return out


def split(ts: TrackedSolver, provision: str, pool, readings: dict, tag: str = "p",
          table: dict | None = None):
    """Top-level split of a pool under one provision."""
    table = PROVISIONS if table is None else table
    r = {**DEFAULT_READINGS, **readings}
    if provision == "s5.1.a.proviso1":
        spec = VEHICLE_PROVISO[r["F1-vehicle-proviso"]] or table["s6a.2"]
    else:
        if provision not in table:
            raise KeyError(provision)
        spec = table[provision]
    rnd = r["F1-round"]
    return allocate(ts, spec["clause"], pool, spec["shares"], spec["holder"], rnd, tag)


def royalty(ts: TrackedSolver, pool, provinces: dict, locals_: dict, dcc_weight, readings: dict,
            tag: str = "r", table: dict | None = None):
    """s7.2 + sch4 + sch4.explanation1: two-level division among the affected units.

    The province and local columns are split among the affected units in proportion to the
    Commission's measure (F1-affected = proportional-by-commission-measure). Under F1-dcc =
    co-recipient the District Coordination Committee takes part of the local column with its weight.
    """
    r = {**DEFAULT_READINGS, **readings}
    rnd = r["F1-round"]
    top = split(ts, "s7.2", pool, readings, tag, table)
    out = {"federation": top["federation"]}
    locs = dict(locals_)
    if r["F1-dcc"] == "co-recipient" and dcc_weight:
        locs["DCC"] = dcc_weight
    extra_to_holder = []
    for col, units in (("province", provinces), ("local", locs)):
        W = sum(units.values())
        ws = {u: F(w, W) for u, w in units.items()} if W else {}
        # holder-keeps: units' floors are paid out and GoN keeps what is left of the column
        sub = allocate(ts, "sch4.explanation1", top[col], ws, None,
                       "holder-keeps" if rnd == "holder-keeps" else rnd, f"{tag}_{col}")
        if rnd == "holder-keeps":
            extra_to_holder.append(top[col] - z3.Sum(list(sub.values())) if sub else top[col])
        out.update(sub)
    if rnd == "holder-keeps":
        fed = z3.Int(f"share_{tag}_federation_total")
        ts.rule("F1-round=holder-keeps@sch4.explanation1",
                fed == top["federation"] + z3.Sum(extra_to_holder))
        out["federation"] = fed
    return out
