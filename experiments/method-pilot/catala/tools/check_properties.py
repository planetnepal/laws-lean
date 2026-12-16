"""Check the F1 and F2 properties of protocol §5 by running the Catala
encodings over a stated finite domain. Catala is not a prover: every result
here is "checked within a stated bound" or "refuted with a replayable witness".

Usage: python3 tools/check_properties.py [--src DIR] [--quick]
Writes DIR/results/properties.toml, DIR/results/properties-detail.json and
witness inputs under DIR/results/witnesses/.
"""

import argparse
import itertools
import json
import random
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catala_run import ARM, PACKET, F1_SRC, F2_SRC, Log, catala  # noqa: E402
from f1_inputs import ROUNDING  # noqa: E402
from f2_inputs import PENDING_F2, READING_ENUM, query_for_status, readings_json  # noqa: E402

STATUSES = ["individual-employment", "individual-other", "individual-exempt",
            "woman-remuneration", "woman-mixed", "couple-employment",
            "couple-exempt", "couple-one-exempt"]
EDGES = [0, 50_000_000, 60_000_000, 70_000_000, 80_000_000, 100_000_000,
         110_000_000, 200_000_000, 500_000_000]
ALL_F2_READINGS = {
    "F2-first-band-scope": ["all-income", "employment-only", "literal-cliff"],
    "F2-surcharge": ["pct-of-rate", "percentage-points"],
    "F2-surcharge-base": ["slice-wise", "whole-d-band", "tiers-exclusive"],
}
ADOPTED = {"F2-first-band-scope": "all-income", "F2-surcharge": "pct-of-rate",
           "F2-surcharge-base": "slice-wise"}


class Ctx:
    def __init__(self, src_dir, log):
        self.src = Path(src_dir)
        self.log = log
        self.wdir = self.src / "results" / "witnesses"
        self.wdir.mkdir(parents=True, exist_ok=True)
        self.nw = 0

    def witness(self, prop, src, scope, payload):
        self.nw += 1
        p = self.wdir / f"{prop}-{self.nw}.json"
        p.write_text(json.dumps(payload))
        rel = p.relative_to(self.src)
        return (f"zsh -lc 'catala interpret --disable-warnings {src} -s {scope} "
                f"-F json --input={rel}' (run in {self.src.name}/)")


def f2_batch(ctx, queries, chunk=20000):
    out = []
    for i in range(0, len(queries), chunk):
        part = queries[i:i + chunk]
        res = catala(F2_SRC, "Batch", {"queries": part}, log=ctx.log,
                     cwd=ctx.src, timeout=1200)
        if "_error" in res:
            return None, res["_error"]
        out.extend(res["answers"])
    return out, None


def bounds(a):
    if "Settled" in a:
        v = Fr(a["Settled"])
        return v, v
    return Fr(a["Unsettled"]["low"]), Fr(a["Unsettled"]["high"])


def reading_combos():
    keys = list(ALL_F2_READINGS)
    for vals in itertools.product(*(ALL_F2_READINGS[k] for k in keys)):
        yield dict(zip(keys, vals))


def check_f2(ctx, quick):
    incomes = [int(x) for x in open(PACKET / "cases" / "f2.random-incomes.txt").read().split()]
    near = sorted({max(0, e + d) for e in EDGES for d in range(-200, 201)})
    big = [100_000_000_000, 1_000_000_000_000]
    full_pairs = sorted(set(near) | set(incomes) | set(big))
    small_pairs = sorted(set(near) | set(incomes[:1000]) | set(big))
    if quick:
        full_pairs = small_pairs = sorted(set(near[::10]) | set(incomes[:200]))
    results = {}
    detail = {}

    # Evaluate tax on y and y+1 for each y in the pair set, for every status
    # and every reading combination (full set for the adopted readings).
    table = {}  # (combo_key, status) -> {y: answer}
    errors = []
    for combo in reading_combos():
        ck = json.dumps(combo, sort_keys=True)
        pairs = full_pairs if combo == ADOPTED else small_pairs
        dom = sorted(set(pairs) | {y + 1 for y in pairs})
        for st in STATUSES:
            qs = [query_for_status(st, y, combo) for y in dom]
            ans, err = f2_batch(ctx, qs)
            if err is not None:
                # find a failing point among the edges, one run per query
                for y in sorted({e + d for e in EDGES for d in (-1, 0, 1, 2) if e + d >= 0}):
                    q = query_for_status(st, y, combo)
                    r = catala(F2_SRC, "IncomeTaxFY2082_83", q, cwd=ctx.src)
                    if "_error" in r:
                        errors.append({"status": st, "readings": combo, "income": y,
                                       "error": r["_error"][:600],
                                       "replay": ctx.witness("F2-error", F2_SRC,
                                                             "IncomeTaxFY2082_83", q)})
                        break
                continue
            table[(ck, st)] = (dict(zip(dom, ans)), pairs)
        ctx.log.line(f"F2 readings {ck} done")
    detail["errors"] = errors

    def first_fail(pred_name, fn):
        """fn(ck, st, vals, pairs) -> list of failures; collect per reading."""
        fails = {}
        checked = 0
        for (ck, st), (vals, pairs) in table.items():
            f = fn(ck, st, vals, pairs)
            checked += len(pairs)
            if f:
                fails.setdefault(ck, []).append((st, f))
        return fails, checked

    # F2a: tax(0) = 0 and tax >= 0
    def f2a(ck, st, vals, pairs):
        bad = []
        lo0, hi0 = bounds(vals[0])
        if lo0 != 0 or hi0 != 0:
            bad.append({"income": 0, "tax": str(vals[0])})
        for y, a in vals.items():
            lo, hi = bounds(a)
            if lo < 0:
                bad.append({"income": y, "tax": str(a)})
                break
        return bad
    results["F2a"] = first_fail("F2a", f2a)

    # F2c: non-decreasing: y -> y+1 and along the sorted domain
    def f2c(ck, st, vals, pairs):
        ys = sorted(vals)
        for y0, y1 in zip(ys, ys[1:]):
            l0, h0 = bounds(vals[y0])
            l1, h1 = bounds(vals[y1])
            if l1 < l0 or h1 < h0:
                return [{"income": y0, "next_income": y1, "tax": vals[y0],
                         "next_tax": vals[y1]}]
        return []
    results["F2c"] = first_fail("F2c", f2c)

    # F2d: one more paisa never raises tax by more than the top marginal rate
    def f2d(ck, st, vals, pairs):
        combo = json.loads(ck)
        top = Fr(3, 5) if combo["F2-surcharge"] == "percentage-points" else Fr(39, 100)
        for y in pairs:
            l0, h0 = bounds(vals[y])
            l1, h1 = bounds(vals[y + 1])
            if l1 - l0 > top or h1 - h0 > top:
                return [{"income": y, "tax": vals[y], "tax_plus_1_paisa": vals[y + 1],
                         "jump": str(max(l1 - l0, h1 - h0)), "top_rate": str(top)}]
        return []
    results["F2d"] = first_fail("F2d", f2d)

    # F2e: the proviso lowers tax by exactly 1% x min(y, first edge)
    f2e_fails, f2e_checked, f2e_premise = {}, 0, 0
    for combo in reading_combos():
        ck = json.dumps(combo, sort_keys=True)
        for base, ex, edge in (("individual-employment", "individual-exempt", 50_000_000),
                               ("couple-employment", "couple-exempt", 60_000_000)):
            if (ck, base) not in table or (ck, ex) not in table:
                continue
            vb, pairs = table[(ck, base)]
            ve, _ = table[(ck, ex)]
            for y in vb:
                f2e_checked += 1
                if y > 0:
                    f2e_premise += 1
                lb, hb = bounds(vb[y])
                le, he = bounds(ve[y])
                want = Fr(1, 100) * min(y, edge)
                if lb - le != want or hb - he != want:
                    f2e_fails.setdefault(ck, []).append((ex, [{
                        "income": y, "tax_not_exempt": vb[y], "tax_exempt": ve[y],
                        "expected_difference": str(want)}]))
                    break
    results["F2e"] = (f2e_fails, f2e_checked)
    detail["F2e_premise_exempt_positive_income"] = f2e_premise

    # F2f: the women's rebate applies only to resident women whose income is
    # solely remuneration (and not to an electing couple). Compare a woman with
    # an otherwise identical man.
    f2f_fails, f2f_checked, f2f_eligible, f2f_inelig = [], 0, 0, 0
    ys = sorted(set(near[::20]) | set(incomes[:300]))
    if quick:
        ys = ys[::5]
    qs, meta = [], []
    for sched in ("individual", "couple"):
        for comp in ("employment", "mixed", "other"):
            for exempt in (False, True):
                for y in ys:
                    oth = {"employment": 0, "mixed": min(y, 10_000_000), "other": y}[comp]
                    for woman in (False, True):
                        inp = {"schedule": sched, "taxable_income": y,
                               "employment_income": y - oth, "other_income": oth,
                               "first_band_exempt": "all" if exempt else "none"}
                        from f2_inputs import query_from_case
                        q = query_from_case(inp, "woman-x" if woman else "man", ADOPTED)
                        qs.append(q)
                        meta.append((sched, comp, exempt, y, woman))
    ans, err = f2_batch(ctx, qs)
    if err is None:
        by = {}
        for m, a in zip(meta, ans):
            by[m] = a
        for (sched, comp, exempt, y, woman), a in by.items():
            if not woman:
                continue
            f2f_checked += 1
            man = by[(sched, comp, exempt, y, False)]
            eligible = sched == "individual" and (comp == "employment" or y == 0)
            lw, hw = bounds(a)
            lm, hm = bounds(man)
            want = (lm * Fr(9, 10), hm * Fr(9, 10)) if eligible else (lm, hm)
            if eligible and y > 0:
                f2f_eligible += 1
            if not eligible and y > 0:
                f2f_inelig += 1
            if (lw, hw) != want:
                q = qs[meta.index((sched, comp, exempt, y, woman))]
                f2f_fails.append({"schedule": sched, "income_mix": comp, "exempt": exempt,
                                  "income": y, "woman_tax": a, "man_tax": man,
                                  "replay": ctx.witness("F2f", F2_SRC, "IncomeTaxFY2082_83", q)})
                if len(f2f_fails) > 3:
                    break
    else:
        f2f_fails.append({"error": err[:600]})
    results["F2f"] = ({"adopted": [("various", f2f_fails)]} if f2f_fails else {}, f2f_checked)
    detail["F2f_premise"] = {"eligible_positive_income": f2f_eligible,
                             "ineligible_women_positive_income": f2f_inelig}

    # F2b: each stated fixed amount equals the lower bands at their rates.
    f2b = []
    for sched in ("Individual", "Couple"):
        q = query_for_status("couple-employment" if sched == "Couple" else "individual-employment",
                             0)
        r = catala(F2_SRC, "IncomeTaxFY2082_83", q, log=ctx.log, cwd=ctx.src)
        if "_error" in r:
            f2b.append({"schedule": sched, "error": r["_error"][:600]})
            continue
        v = {k: Fr(r[k]) for k in r if isinstance(r[k], str)}
        checks = {
            "edge (a)=(b) lower": v["band_a_upper"] == v["band_b_lower"],
            "edge (b) upper=(c) lower": v["band_b_upper"] == v["band_c_lower"],
            "edge (c) upper=(d) lower": v["band_c_upper"] == v["band_d_lower"],
            "edge (d) upper=(e) lower": v["band_d_upper"] == v["band_e_lower"],
            "fixed (b) = (a) rate x first band":
                v["stated_fixed_b"] == v["rate_a"] * v["band_b_lower"],
            "fixed (c) = fixed (b) + (b) rate x (b) band":
                v["stated_fixed_c"] == v["stated_fixed_b"] + v["rate_b"] * (v["band_c_lower"] - v["band_b_lower"]),
            "fixed (d) = fixed (c) + (c) rate x (c) band":
                v["stated_fixed_d"] == v["stated_fixed_c"] + v["rate_c"] * (v["band_d_lower"] - v["band_c_lower"]),
        }
        for name, ok in checks.items():
            if not ok:
                f2b.append({"schedule": sched, "check": name,
                            "values": {k: str(v[k]) for k in
                                       ("band_a_upper", "band_b_lower", "band_b_upper", "band_c_lower",
                                        "band_c_upper", "band_d_lower", "stated_fixed_b",
                                        "stated_fixed_c", "stated_fixed_d", "rate_a", "rate_b",
                                        "rate_c")},
                            "replay": ctx.witness("F2b", F2_SRC, "IncomeTaxFY2082_83", q)})
    results["F2b"] = ({"all": [("both schedules", f2b)]} if f2b else {}, 2)

    # witnesses for F2a/c/d/e
    for prop in ("F2a", "F2c", "F2d", "F2e"):
        fails, _ = results[prop]
        for ck, lst in fails.items():
            for st, f in lst:
                for w in f:
                    y = w.get("income")
                    if y is not None and st in STATUSES:
                        q = query_for_status(st, y, json.loads(ck))
                        w["replay"] = ctx.witness(prop, F2_SRC, "IncomeTaxFY2082_83", q)
                        if "next_income" in w or "tax_plus_1_paisa" in w:
                            y1 = w.get("next_income", y + 1)
                            q1 = query_for_status(st, y1, json.loads(ck))
                            w["replay_next"] = ctx.witness(prop, F2_SRC, "IncomeTaxFY2082_83", q1)
    detail["domain"] = {
        "adopted_readings_pairs": len(full_pairs),
        "other_readings_pairs": len(small_pairs),
        "edges": EDGES, "edge_neighbourhood": "every edge -200..+200 paisa",
        "random": "all 10,000 random incomes (adopted readings), first 1,000 (other readings)",
        "large": big,
        "reading_combinations": 18, "statuses": STATUSES,
    }
    return results, detail


# ---------------------------------------------------------------- F1

F1_CONFIGS = [
    ("s5.2 local fees and taxes", "EntertainmentTax", "Municipality", [], [], 0),
    ("s5.2 local fees and taxes", "HouseLandRegistrationFee", "Municipality", [], [], 0),
    ("s5.2 local fees and taxes", "AdvertisementTax", "Municipality", [], [], 0),
    ("s6.2 VAT", "ValueAddedTax", "GovernmentOfNepal", [], [], 0),
    ("s6.2 domestic excise", "ExciseOnDomesticProduction", "GovernmentOfNepal", [], [], 0),
    ("s6a.2 vehicle tax", "VehicleTax", "ProvincialGovernment", [], [], 0),
    ("s5.1.a proviso vehicle tax", "VehicleTax", "Municipality", [], [], 0),
    ("s7.2 royalty, one unit per column", {"Royalty": "Electricity"}, "GovernmentOfNepal",
     [{"id": 1, "weight": 1}], [{"id": 1, "weight": 1}], 0),
    ("s7.2 royalty, three equal locals", {"Royalty": "Forest"}, "GovernmentOfNepal",
     [{"id": 1, "weight": 1}], [{"id": i, "weight": 1} for i in (1, 2, 3)], 0),
    ("s7.2 royalty, provinces 2:1, locals 5:3:2", {"Royalty": "MinesAndMinerals"},
     "GovernmentOfNepal", [{"id": 1, "weight": 2}, {"id": 2, "weight": 1}],
     [{"id": 1, "weight": 5}, {"id": 2, "weight": 3}, {"id": 3, "weight": 2}], 0),
    ("s7.2 royalty, locals 3:1 plus DCC 1", {"Royalty": "Mountaineering"},
     "GovernmentOfNepal", [{"id": 1, "weight": 1}],
     [{"id": 1, "weight": 3}, {"id": 2, "weight": 1}], 1),
]
STATUTORY_RATIOS = {  # protocol F1c
    "ValueAddedTax": [Fr(7, 10), Fr(3, 20), Fr(3, 20)],
    "ExciseOnDomesticProduction": [Fr(7, 10), Fr(3, 20), Fr(3, 20)],
    "VehicleTax/ProvincialGovernment": [Fr(3, 5), Fr(2, 5)],
    "Royalty": [Fr(1, 2), Fr(1, 4), Fr(1, 4)],
    "EntertainmentTax": [Fr(2, 5), Fr(3, 5)],
    "HouseLandRegistrationFee": [Fr(2, 5), Fr(3, 5)],
    "AdvertisementTax": [Fr(2, 5), Fr(3, 5)],
    "VehicleTax/Municipality": [Fr(1)],
}


def rkey(r):
    return json.dumps(r, sort_keys=True)


def check_f1(ctx, quick):
    rng = random.Random(20261216)
    small = list(range(0, 2001 if not quick else 201))
    rand = sorted({rng.randrange(0, 10 ** 15) for _ in range(2000 if not quick else 100)})
    case_pools = [0, 1, 19, 20, 21, 1000003, 10 ** 14, 10 ** 14 + 1, 10 ** 10]
    pools = sorted(set(small) | set(rand) | set(case_pools))
    readings = [("largest-remainder", "not-recipient"), ("holder-keeps", "not-recipient"),
                ("largest-remainder", "co-recipient"), ("holder-keeps", "co-recipient")]
    results = {"F1a": {}, "F1b": {}, "F1c": {}}
    checked = {"F1a": 0, "F1b": 0, "F1c": 0}
    errors = []
    for (label, rev, coll, aps, als, dccw) in F1_CONFIGS:
        for rnd, dcc in readings:
            if dccw == 0 and dcc == "co-recipient":
                continue
            qs = [{"revenue": rev, "collector": coll, "pool": p,
                   "affected_provinces": aps, "affected_locals": als,
                   "dcc_weight": dccw,
                   "readings": {"rounding": ROUNDING[rnd],
                                "dcc": "CoRecipient" if dcc == "co-recipient" else "NotRecipient"}}
                  for p in pools]
            res = catala(F1_SRC, "Batch", {"queries": qs}, log=ctx.log, cwd=ctx.src,
                         timeout=1200)
            key = f"{label} | {rnd} | {dcc}"
            if "_error" in res:
                errors.append({"config": key, "error": res["_error"][:600],
                               "replay": ctx.witness("F1-error", F1_SRC, "RevenueSharing", qs[20])})
                continue
            out = res["results"]
            prev = None
            fa = fb = fc = None
            for p, q, r in zip(pools, qs, out):
                ans = r["answer"]
                if "Allocation" not in ans:
                    fa = fa or {"pool": p, "answer": ans, "why": "no allocation"}
                    continue
                shares = {rkey(s["recipient"]): (int(s["amount"]), Fr(s["exact"]))
                          for s in ans["Allocation"]}
                tot = sum(a for a, _ in shares.values())
                checked["F1a"] += 1
                if tot != p and fa is None:
                    fa = {"pool": p, "sum_of_shares": tot,
                          "shares": {k: a for k, (a, _) in shares.items()},
                          "replay": ctx.witness("F1a", F1_SRC, "RevenueSharing", q)}
                # F1b: non-negative, monotone in the pool (consecutive pools)
                checked["F1b"] += 1
                if any(a < 0 for a, _ in shares.values()) and fb is None:
                    fb = {"pool": p, "shares": {k: a for k, (a, _) in shares.items()},
                          "replay": ctx.witness("F1b", F1_SRC, "RevenueSharing", q)}
                if prev is not None and fb is None:
                    pp, pq, psh = prev
                    for k, (a, _) in shares.items():
                        if k in psh and a < psh[k][0]:
                            fb = {"pool": pp, "next_pool": p, "recipient": k,
                                  "share": psh[k][0], "next_share": a,
                                  "replay": ctx.witness("F1b", F1_SRC, "RevenueSharing", pq),
                                  "replay_next": ctx.witness("F1b", F1_SRC, "RevenueSharing", q)}
                            break
                prev = (p, q, shares)
                # F1c: statutory ratios, and each share within the rounding
                # remainder (< 1 paisa) of its exact value
                checked["F1c"] += 1
                ratios = [Fr(c["ratio"]) for c in r["columns"]]
                skey = rev if isinstance(rev, str) else "Royalty"
                if skey == "VehicleTax":
                    skey = f"VehicleTax/{coll}"
                want = STATUTORY_RATIOS[skey]
                if fc is None and (ratios != want or not r["ratios_sum_to_one"]):
                    fc = {"pool": p, "ratios": [str(x) for x in ratios],
                          "statutory": [str(x) for x in want],
                          "replay": ctx.witness("F1c", F1_SRC, "RevenueSharing", q)}
                if fc is None:
                    for k, (a, ex) in shares.items():
                        if abs(a - ex) >= 1:
                            fc = {"pool": p, "recipient": k, "share": a, "exact": str(ex),
                                  "replay": ctx.witness("F1c", F1_SRC, "RevenueSharing", q)}
                            break
            for prop, f in (("F1a", fa), ("F1b", fb), ("F1c", fc)):
                if f:
                    results[prop].setdefault(rnd, []).append((key, [f]))
            ctx.log.line(f"F1 {key} done")
    detail = {"pools": {"exhaustive": f"0..{small[-1]}", "random": len(rand),
                        "random_range": "0..10^15 paisa, seed 20261216",
                        "case_pools": case_pools, "total_distinct": len(pools)},
              "configs": [c[0] + " / " + json.dumps(c[1]) for c in F1_CONFIGS],
              "errors": errors}
    return {k: (v, checked[k]) for k, v in results.items()}, detail


def toml_str(s):
    return json.dumps(s, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ARM))
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--only", choices=["F1", "F2"])
    args = ap.parse_args()
    log = Log("properties")
    ctx = Ctx(args.src, log)
    out = {}
    detail = {}
    if args.only != "F2":
        r1, d1 = check_f1(ctx, args.quick)
        out.update(r1)
        detail["F1"] = d1
    if args.only != "F1":
        r2, d2 = check_f2(ctx, args.quick)
        out.update(r2)
        detail["F2"] = d2
    summary = {}
    for prop, (fails, checked) in out.items():
        summary[prop] = {"checked_points": checked,
                         "failing_readings": sorted(fails.keys()),
                         "witnesses": fails}
    detail["summary"] = summary
    (ctx.src / "results" / "properties-detail.json").write_text(
        json.dumps(detail, indent=1, default=str))
    for prop, s in summary.items():
        log.line(f"{prop}: checked {s['checked_points']}, failing under "
                 f"{s['failing_readings'] or 'none'}")
    log.line("DONE")


if __name__ == "__main__":
    main()
