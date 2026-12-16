"""Check the F2 properties of protocol §5 (F2a-F2f per fiscal year, and F2g,
the year-over-year difference) by running the Catala encoding over a stated
finite domain. Catala is not a prover: every result here is "checked within a
stated bound" or "refuted with a replayable witness".

Usage: python3 tools/check_properties.py [--src DIR] [--quick] [--year Y|--only-f2g]
Writes DIR/results/properties-detail.json and witness inputs under
DIR/results/witnesses/. properties.toml is written by hand from the detail.
"""

import argparse
import itertools
import json
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catala_run import ARM, PACKET, F2_SRC, Log, catala  # noqa: E402
from f2_inputs import query_for_status  # noqa: E402

STATUSES = ["individual-employment", "individual-other", "individual-exempt",
            "woman-remuneration", "woman-mixed", "couple-employment",
            "couple-exempt", "couple-one-exempt"]
EDGES_BY_YEAR = {
    "2082-83": [0, 50_000_000, 60_000_000, 70_000_000, 80_000_000, 100_000_000,
                110_000_000, 200_000_000, 500_000_000],
    "2083-84": [0, 100_000_000, 150_000_000, 250_000_000, 400_000_000],
}
READINGS_BY_YEAR = {
    "2082-83": {
        "F2-first-band-scope": ["all-income", "employment-only", "literal-cliff"],
        "F2-surcharge": ["pct-of-rate", "percentage-points"],
        "F2-surcharge-base": ["slice-wise", "whole-d-band", "tiers-exclusive"],
    },
    # the surcharge disputes name FY 2082/83 clauses only; the FY 2083/84 scope
    # does not read those switches, so they stay at the adopted values.
    "2083-84": {
        "F2-first-band-scope": ["all-income", "employment-only", "literal-cliff"],
        "F2-surcharge": ["pct-of-rate"],
        "F2-surcharge-base": ["slice-wise"],
    },
}
ADOPTED = {"F2-first-band-scope": "all-income", "F2-surcharge": "pct-of-rate",
           "F2-surcharge-base": "slice-wise"}
FIRST_EDGE = {("2082-83", "individual"): 50_000_000, ("2082-83", "couple"): 60_000_000,
              ("2083-84", "individual"): 100_000_000, ("2083-84", "couple"): 100_000_000}
YEAR_SCOPE = {"2082-83": "IncomeTaxFY2082_83", "2083-84": "IncomeTaxFY2083_84"}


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


def reading_combos(year):
    allr = READINGS_BY_YEAR[year]
    keys = list(allr)
    for vals in itertools.product(*(allr[k] for k in keys)):
        yield dict(zip(keys, vals))


def check_f2(ctx, quick, year):
    EDGES = EDGES_BY_YEAR[year]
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
    for combo in reading_combos(year):
        ck = json.dumps(combo, sort_keys=True)
        pairs = full_pairs if combo == ADOPTED else small_pairs
        dom = sorted(set(pairs) | {y + 1 for y in pairs})
        for st in STATUSES:
            qs = [query_for_status(st, y, combo, year) for y in dom]
            ans, err = f2_batch(ctx, qs)
            if err is not None:
                # find a failing point among the edges, one run per query
                for y in sorted({e + d for e in EDGES for d in (-1, 0, 1, 2) if e + d >= 0}):
                    q = query_for_status(st, y, combo, year)
                    r = catala(F2_SRC, "IncomeTax", q, cwd=ctx.src)
                    if "_error" in r:
                        errors.append({"status": st, "readings": combo, "income": y,
                                       "error": r["_error"][:600],
                                       "replay": ctx.witness("F2-error", F2_SRC,
                                                             "IncomeTax", q)})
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
        if year == "2083-84":
            top = Fr(29, 100)
        else:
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
    for combo in reading_combos(year):
        ck = json.dumps(combo, sort_keys=True)
        for base, ex, edge in (("individual-employment", "individual-exempt",
                                FIRST_EDGE[(year, "individual")]),
                               ("couple-employment", "couple-exempt",
                                FIRST_EDGE[(year, "couple")])):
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
                        q = query_from_case(inp, "woman-x" if woman else "man", ADOPTED, year)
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
                                  "replay": ctx.witness("F2f", F2_SRC, "IncomeTax", q)})
                if len(f2f_fails) > 3:
                    break
    else:
        f2f_fails.append({"error": err[:600]})
    results["F2f"] = ({"adopted": [("various", f2f_fails)]} if f2f_fails else {}, f2f_checked)
    detail["F2f_premise"] = {"eligible_positive_income": f2f_eligible,
                             "ineligible_women_positive_income": f2f_inelig}

    # F2b: each stated fixed amount equals the lower bands at their rates.
    # The numbers are read from the outputs of the year's schedule scope.
    f2b = []
    for sched in ("Individual", "Couple"):
        q = query_for_status("couple-employment" if sched == "Couple" else "individual-employment",
                             0, None, year)
        q.pop("fiscal_year")
        r = catala(F2_SRC, YEAR_SCOPE[year], q, log=ctx.log, cwd=ctx.src)
        if "_error" in r:
            f2b.append({"schedule": sched, "error": r["_error"][:600]})
            continue
        v = {k: Fr(r[k]) for k in r if isinstance(r[k], str)}
        checks = {
            "edge (a)=(b) lower": v["band_a_upper"] == v["band_b_lower"],
            "edge (b) upper=(c) lower": v["band_b_upper"] == v["band_c_lower"],
            "edge (c) upper=(d) lower": v["band_c_upper"] == v["band_d_lower"],
            "fixed (b) = (a) rate x first band":
                v["stated_fixed_b"] == v["rate_a"] * v["band_b_lower"],
            "fixed (c) = fixed (b) + (b) rate x (b) band":
                v["stated_fixed_c"] == v["stated_fixed_b"] + v["rate_b"] * (v["band_c_lower"] - v["band_b_lower"]),
            "fixed (d) = fixed (c) + (c) rate x (c) band":
                v["stated_fixed_d"] == v["stated_fixed_c"] + v["rate_c"] * (v["band_d_lower"] - v["band_c_lower"]),
        }
        if year == "2082-83":
            checks["edge (d) upper=(e) lower"] = v["band_d_upper"] == v["band_e_lower"]
        else:
            # clause (d) has no upper edge; (e) starts inside it and adds points
            checks["(e) starts inside (d)"] = v["band_e_lower"] > v["band_d_lower"]
            checks["(e) marginal = (d) rate + points"] = \
                v["marginal_rate_e"] == v["rate_d"] + v["surcharge_points_e"]
        for name, ok in checks.items():
            if not ok:
                f2b.append({"schedule": sched, "check": name,
                            "values": {k: str(x) for k, x in v.items()},
                            "replay": ctx.witness("F2b", F2_SRC, YEAR_SCOPE[year], q)})
        detail.setdefault("F2b_values", {})[sched] = {k: str(x) for k, x in v.items()}
        detail.setdefault("F2b_checks", {})[sched] = checks
    results["F2b"] = ({"all": [("both schedules", f2b)]} if f2b else {}, 2)

    # witnesses for F2a/c/d/e
    for prop in ("F2a", "F2c", "F2d", "F2e"):
        fails, _ = results[prop]
        for ck, lst in fails.items():
            for st, f in lst:
                for w in f:
                    y = w.get("income")
                    if y is not None and st in STATUSES:
                        q = query_for_status(st, y, json.loads(ck), year)
                        w["replay"] = ctx.witness(prop, F2_SRC, "IncomeTax", q)
                        if "next_income" in w or "tax_plus_1_paisa" in w:
                            y1 = w.get("next_income", y + 1)
                            q1 = query_for_status(st, y1, json.loads(ck), year)
                            w["replay_next"] = ctx.witness(prop, F2_SRC, "IncomeTax", q1)
    detail["domain"] = {
        "adopted_readings_pairs": len(full_pairs),
        "other_readings_pairs": len(small_pairs),
        "edges": EDGES, "edge_neighbourhood": "every edge -200..+200 paisa",
        "random": "all 10,000 random incomes (adopted readings), first 1,000 (other readings)",
        "large": big,
        "reading_combinations": len(list(reading_combos(year))), "statuses": STATUSES,
    }
    return results, detail


# ---------------------------------------------------------------- F2g

def sign(x):
    return (x > 0) - (x < 0)


def runs_of_sign(ys, diffs):
    """Group the sorted sample points into runs of equal sign of the
    difference. A change of sign between two consecutive points y0 < y1 is
    reported as lying in (y0, y1]."""
    out = []
    for y, d in zip(ys, diffs):
        sg = sign(d)
        if out and out[-1]["sign"] == sg:
            out[-1]["to"] = y
            out[-1]["min"] = min(out[-1]["min"], d)
            out[-1]["max"] = max(out[-1]["max"], d)
        else:
            out.append({"sign": sg, "from": y, "prev": out[-1]["to"] if out else None,
                        "to": y, "min": d, "max": d})
    return out


def check_f2g(ctx, quick):
    """FY 2083/84 minus FY 2082/83, per status and income, on the union of
    both years' edges (+-200 paisa), the random incomes and two large incomes.
    Readings are paired: the same F2-first-band-scope in both years; the
    FY 2082/83 surcharge readings vary (adopted over the full domain)."""
    incomes = [int(x) for x in open(PACKET / "cases" / "f2.random-incomes.txt").read().split()]
    edges = sorted(set(EDGES_BY_YEAR["2082-83"]) | set(EDGES_BY_YEAR["2083-84"]))
    near = sorted({max(0, e + d) for e in edges for d in range(-200, 201)})
    big = [100_000_000_000, 1_000_000_000_000]
    full = sorted(set(near) | set(incomes) | set(big))
    small = sorted(set(near) | set(incomes[:1000]) | set(big))
    if quick:
        full = small = sorted(set(near[::10]) | set(incomes[:200]))
    detail = {"edges_union": edges, "points_adopted": len(full), "points_other": len(small),
              "by_readings": {}}
    any_positive = []
    for combo in reading_combos("2082-83"):
        ck = json.dumps(combo, sort_keys=True)
        ys = full if combo == ADOPTED else small
        per_status = {}
        for st in STATUSES:
            q82 = [query_for_status(st, y, combo, "2082-83") for y in ys]
            q83 = [query_for_status(st, y, combo, "2083-84") for y in ys]
            a82, e1 = f2_batch(ctx, q82)
            a83, e2 = f2_batch(ctx, q83)
            if e1 or e2:
                per_status[st] = {"error": (e1 or e2)[:600]}
                continue
            lo_d, hi_d, iv_hi = [], [], []
            for x82, x83 in zip(a82, a83):
                l2, h2 = bounds(x82)
                l3, h3 = bounds(x83)
                lo_d.append(l3 - l2)
                hi_d.append(h3 - h2)
                iv_hi.append(h3 - l2)   # least favourable to FY 2083/84
            rec = {"settled_both_years": lo_d == hi_d}
            ends = [("difference", lo_d)] if lo_d == hi_d else \
                [("low end", lo_d), ("high end", hi_d),
                 ("interval, FY 2083/84 high minus FY 2082/83 low", iv_hi)]
            for name, ds in ends:
                runs = runs_of_sign(ys, ds)
                rec[name] = [{"sign": {1: "positive", 0: "zero", -1: "negative"}[r["sign"]],
                              "first_point": r["from"], "previous_point": r["prev"],
                              "last_point": r["to"], "min": str(r["min"]), "max": str(r["max"])}
                             for r in runs]
                mx = max(ds)
                # the interval line pairs different resolutions of the
                # couple gap in the two years; it is reported, not counted
                if mx > 0 and not name.startswith("interval"):
                    i = ds.index(mx)
                    any_positive.append({"readings": combo, "status": st, "end": name,
                                         "income": ys[i], "difference": str(mx)})
            i = lo_d.index(min(lo_d))
            rec["most_negative"] = {
                "income": ys[i], "difference": str(lo_d[i]),
                "replay_fy2083_84": ctx.witness("F2g", F2_SRC, "IncomeTax", q83[i]),
                "replay_fy2082_83": ctx.witness("F2g", F2_SRC, "IncomeTax", q82[i])}
            if combo == ADOPTED:
                rec["values"] = {str(y): str(d) for y, d in zip(ys, lo_d)
                                 if y % 10_000_000 == 0 and y <= 600_000_000}
            per_status[st] = rec
        detail["by_readings"][ck] = per_status
        ctx.log.line(f"F2g readings {ck} done")
    for w in any_positive[:20]:
        st, y = w["status"], w["income"]
        w["replay_fy2083_84"] = ctx.witness("F2g", F2_SRC, "IncomeTax",
                                            query_for_status(st, y, w["readings"], "2083-84"))
        w["replay_fy2082_83"] = ctx.witness("F2g", F2_SRC, "IncomeTax",
                                            query_for_status(st, y, w["readings"], "2082-83"))
    detail["positive_points"] = any_positive
    return detail


def toml_str(s):
    return json.dumps(s, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ARM))
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--year", choices=["2082-83", "2083-84"])
    ap.add_argument("--only-f2g", action="store_true")
    args = ap.parse_args()
    log = Log("properties")
    ctx = Ctx(args.src, log)
    detail = {}
    years = [] if args.only_f2g else ([args.year] if args.year else ["2083-84", "2082-83"])
    for year in years:
        out, d2 = check_f2(ctx, args.quick, year)
        summary = {}
        for prop, (fails, checked) in out.items():
            summary[prop] = {"checked_points": checked,
                             "failing_readings": sorted(fails.keys()),
                             "witnesses": fails}
        d2["summary"] = summary
        detail[f"F2 FY {year}"] = d2
        for prop, sm in summary.items():
            log.line(f"FY {year} {prop}: checked {sm['checked_points']}, failing under "
                     f"{sm['failing_readings'] or 'none'}")
    if not args.year:
        detail["F2g"] = check_f2g(ctx, args.quick)
        log.line(f"F2g: positive points {len(detail['F2g']['positive_points'])}")
    name = "properties-detail.json" if not (args.year or args.only_f2g) else \
        f"properties-detail-{args.year or 'f2g'}.json"
    if args.quick:
        name = name.replace(".json", "-quick.json")
    (ctx.src / "results" / name).write_text(json.dumps(detail, indent=1, default=str))
    log.line(f"wrote results/{name}")
    log.line("DONE")


if __name__ == "__main__":
    main()
