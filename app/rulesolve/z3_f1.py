"""Slice F1 in Z3: revenue sharing under the Intergovernmental Fiscal Arrangement Act 2074.

Ported from the method pilot's Z3 arm (experiments/method-pilot/z3/src/f1_model.py and f1_cases.py).
The sharing table (each recipient's percentage and who holds the money) is read from
data/rules/np/f1/*.rule, the same facts the Lean data is generated from; the rest is hand-written.

Shares are integer paisa. The Act states only exact percentages (dispute F1-round, pending), so the
conversion to paisa is a switchable convention:
  largest-remainder  floor every exact share, give the leftover paisa one each to the largest
                     fractional parts, ties in listed order; where the Act divides again (s7 units),
                     round at each division.
  holder-keeps       floor every share paid out; the holder keeps the remainder.
  D-act-silent       (properties only) any allocation that conserves the pool with every share less
                     than one paisa from its exact value; not a function.
"""

from __future__ import annotations

from fractions import Fraction as F
from math import lcm
from pathlib import Path

import z3

from app.rulesolve.lean_gen import RULES_F1, facts
from app.rulesolve.z3_common import TrackedSolver

ROUNDINGS = ["largest-remainder", "holder-keeps"]
DEFAULT_READINGS = {"F1-round": "largest-remainder", "F1-dcc": "not-recipient",
                    "F1-vehicle-proviso": "local-keeps-all", "F1-affected": "proportional-by-commission-measure"}
# s5.1.a.proviso1: vehicle tax on tanga/rickshaw/auto-/e-rickshaw is set and collected by the
# municipality; s6a.1 pools only tax "levied and collected by the province", so under
# F1-vehicle-proviso = local-keeps-all no sharing rule applies and the municipality keeps it (s26).
VEHICLE_PROVISO = {"shares": {"province": F(0), "local": F(1)}, "holder": "local", "clause": "s5.1.a.proviso1"}
CLAUSE = {"s7.2": "sch4"}          # the tracking name the pilot used for the royalty split


def tables(directory: Path = RULES_F1) -> dict:
    """{provision: {"shares": {level: Fraction}, "holder": level, "clause": id, "rules": {ids}}}"""
    out = {}
    for rf, a in facts(directory):
        prov = a.args[0].name.replace("_", ".")
        t = out.setdefault(prov, {"shares": {}, "holder": None, "clause": CLAUSE.get(prov, prov), "rules": set()})
        t["rules"].add(rf.header["id"])
        if a.predicate == "share":
            t["shares"][a.args[1].name] = F(int(a.args[2].name), 100)
        elif a.predicate == "holder":
            t["holder"] = a.args[1].name
        else:
            raise ValueError(f"{rf.path}: unknown predicate {a.predicate}")
    return out


def allocate(ts: TrackedSolver, clause: str, pool, shares: dict, holder: str | None, rounding: str, tag: str):
    """Integer shares of `pool` by the `shares` ratios under `rounding`. Returns ({recipient: Int}, helpers)."""
    names = list(shares)
    d = lcm(*[s.denominator for s in shares.values()]) if shares else 1
    n = {k: shares[k].numerator * (d // shares[k].denominator) for k in names}
    out = {k: z3.Int(f"share_{tag}_{k}") for k in names}
    fl = {k: z3.Int(f"floor_{tag}_{k}") for k in names}
    helpers = list(fl.values())
    if not names:
        ts.rule(f"{clause}:conserve", pool == 0)   # no recipient: the pool must go somewhere
        return out, helpers
    for k in names:
        ts.rule(f"{clause}:floor", z3.And(d * fl[k] <= n[k] * pool, n[k] * pool < d * fl[k] + d))
        ts.cand.append((fl[k], (n[k] * pool) / d))     # Int division: the floor, for pool >= 0
    if rounding == "largest-remainder":
        b = {k: z3.Int(f"bonus_{tag}_{k}") for k in names}
        helpers += list(b.values())
        rem = {k: n[k] * pool - d * fl[k] for k in names}
        conv = f"F1-round=largest-remainder@{clause}"
        for k in names:
            ts.rule(conv, z3.And(b[k] >= 0, b[k] <= 1, out[k] == fl[k] + b[k]))
        ts.rule(conv, z3.Sum([b[k] for k in names]) == pool - z3.Sum([fl[k] for k in names]))
        for i, ki in enumerate(names):
            for j, kj in enumerate(names):
                if ki != kj:
                    # kj got a paisa and ki did not -> kj's remainder is larger, or equal and kj first
                    better = z3.Or(rem[kj] > rem[ki], z3.And(rem[kj] == rem[ki], j < i)) if j < i else rem[kj] > rem[ki]
                    ts.rule(conv, z3.Implies(z3.And(b[kj] == 1, b[ki] == 0), better))
        # explicit answer: the leftover paisa go to the recipients ranked first by remainder, ties in order
        left = pool - z3.Sum([fl[k] for k in names])
        for i, ki in enumerate(names):
            rank = z3.Sum([z3.If(z3.Or(rem[kj] > rem[ki], z3.And(rem[kj] == rem[ki], j < i)), 1, 0)
                           for j, kj in enumerate(names) if kj != ki] or [z3.IntVal(0)])
            ts.cand += [(b[ki], z3.If(rank < left, 1, 0)), (out[ki], fl[ki] + b[ki])]
    elif rounding == "holder-keeps":
        conv = f"F1-round=holder-keeps@{clause}"
        for k in names:
            if k != holder:
                ts.rule(conv, out[k] == fl[k])
                ts.cand.append((out[k], fl[k]))
        if holder in names:
            ts.rule(conv, out[holder] == pool - z3.Sum([out[k] for k in names if k != holder]))
            ts.cand.append((out[holder], pool - z3.Sum([out[k] for k in names if k != holder])))
    elif rounding == "D-act-silent":
        # the admissible class (properties only; not a function): conserve the pool, every share >= 0
        # and less than one paisa from its exact value
        conv = f"F1-round=D@{clause}"
        ts.rule(conv, z3.Sum([out[k] for k in names]) == pool)
        for k in names:
            ts.rule(conv, z3.And(out[k] >= 0, d * out[k] - n[k] * pool < d, n[k] * pool - d * out[k] < d))
    else:
        raise ValueError(rounding)
    return out, helpers


def split(ts: TrackedSolver, provision: str, pool, readings: dict, table: dict, tag: str = "p"):
    r = {**DEFAULT_READINGS, **readings}
    if provision == "s5.1.a.proviso1":
        spec = VEHICLE_PROVISO if r["F1-vehicle-proviso"] == "local-keeps-all" else \
            table.get("s6a.2") or {"shares": {}, "holder": None, "clause": "s6a.2"}
    else:
        # a provision with no sharing rule: no recipient, so the rules require an empty pool
        spec = table.get(provision) or {"shares": {}, "holder": None, "clause": provision}
    return allocate(ts, spec["clause"], pool, spec["shares"], spec["holder"], r["F1-round"], tag)


def royalty(ts: TrackedSolver, pool, provinces: dict, locals_: dict, dcc_weight, readings: dict, table: dict, tag: str = "r"):
    """s7.2 + sch4 + sch4.explanation1: the province and local columns are divided among the affected
    units in proportion to the Commission's measure; under F1-dcc = co-recipient the District
    Coordination Committee shares the local column with its weight."""
    r = {**DEFAULT_READINGS, **readings}
    rnd = r["F1-round"]
    top, helpers = split(ts, "s7.2", pool, readings, table, tag)
    out = {"federation": top["federation"]}
    locs = dict(locals_)
    if r["F1-dcc"] == "co-recipient" and dcc_weight:
        locs["DCC"] = dcc_weight
    kept = []
    for col, units in (("province", provinces), ("local", locs)):
        W = sum(units.values())
        ws = {u: F(w, W) for u, w in units.items()} if W else {}
        sub, h = allocate(ts, "sch4.explanation1", top[col], ws, None, rnd, f"{tag}_{col}")
        helpers += h + [top[col]]
        if rnd == "holder-keeps":       # the units' floors are paid out; GoN keeps the rest of the column
            kept.append(top[col] - z3.Sum(list(sub.values())) if sub else top[col])
        out.update(sub)
    if rnd == "holder-keeps":
        fed = z3.Int(f"share_{tag}_federation_total")
        helpers.append(top["federation"])
        ts.rule("F1-round=holder-keeps@sch4.explanation1", fed == top["federation"] + z3.Sum(kept))
        ts.cand.append((fed, top["federation"] + z3.Sum(kept)))
        out["federation"] = fed
    return out, helpers


def encode(ts: TrackedSolver, inp: dict, readings: dict, table: dict, pool=None):
    """The rules for one input (the pool may be symbolic). Returns ({recipient: Int}, helpers)."""
    pool = z3.Int("pool") if pool is None else pool
    ts.fact(pool >= 0)
    if "affected_provinces" in inp or "affected_locals" in inp:
        return royalty(ts, pool, inp.get("affected_provinces", {}), inp.get("affected_locals", {}),
                       inp.get("dcc_weight", 0), readings, table)
    return split(ts, inp["provision"], pool, readings, table)


def solve(inp: dict, readings: dict, table: dict) -> dict:
    ts = TrackedSolver()
    pool = z3.Int("pool")
    ts.fact(pool == inp["pool"])
    out, _ = encode(ts, inp, readings, table, pool)
    r = ts.check()
    if r == z3.unsat:
        return {"unsat": ts.minimal_core()}
    if r != z3.sat:
        return {"unknown": str(r)}
    m = ts.s.model()
    vals = {k: m.eval(v, model_completion=True).as_long() for k, v in out.items()}
    ts.fact(z3.Or([v != vals[k] for k, v in out.items()]))      # is the answer the only one?
    return {"shares": vals, "unique": ts.check() == z3.unsat}


def outcome(inp: dict, readings: dict, table: dict) -> tuple[dict, str]:
    """The outcome under `readings`; with no F1-round reading every test convention must agree."""
    conventions = [readings["F1-round"]] if "F1-round" in readings else ROUNDINGS
    results = [(c, solve(inp, {**readings, "F1-round": c}, table)) for c in conventions]
    if all("unsat" in r for _, r in results):
        core = results[0][1]["unsat"]
        note = f"no allocation satisfies the rules (core {core})"
        if any(c.endswith(":conserve") and not c.startswith("sch4") for c in core):
            return {"unsupported": f"no rule shares this money (core {core})"}, note
        if "sch4.explanation1:conserve" in core:
            return ({"unsettled": "The Act does not say who takes the 25% local column when no local level is affected."}
                    if not inp.get("affected_locals") else
                    {"unsettled": "The Act does not say who takes the 25% province column when no province is affected."}), note
        return {"unsupported": note}, note
    if any("shares" not in r for _, r in results):
        return {"unsupported": str(results)}, str(results)
    shares = [r["shares"] for _, r in results]
    uniq = all(r["unique"] for _, r in results)
    if all(s == shares[0] for s in shares):
        return {"shares": shares[0]}, f"conventions {conventions} agree; unique={uniq}"
    return ({"unsettled": {c: r["shares"] for c, r in results}}, f"conventions disagree; unique={uniq}")
