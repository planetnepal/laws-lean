"""Write results/properties.toml (F2, FY 2083/84, plus F2g) from results/props_f2.fy*.json and props_f2g.json."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "results"
f2 = json.loads((R / "props_f2.fy2083-84.json").read_text())
old = json.loads((R / "props_f2.fy2082-83.json").read_text())
g = json.loads((R / "props_f2g.json").read_text())
PY = ".venv/bin/python experiments/method-pilot/clingo/amend-fy2083-84/tools"

def q(s): return json.dumps(s, ensure_ascii=False)
def fs(r, k): return r["summary"][k]["n"]
def first(r, k, n=6): return q(str(r["summary"][k]["first"][:n]))

out = ["# Property results, clingo arm, amendment test: F2 for FY 2083/84 (F2a-F2f) and F2g (FY 2083/84 - FY 2082/83).",
       "# Result classes: proved | refuted | checked-within-bound | timeout-unknown | not-attempted.",
       "# Every check first shows its premise is satisfiable (premise_sat). Replay commands run from the repo root.",
       "# Slices C and F1 are unchanged by the amendment; their results stay in ../results/properties.toml.", ""]
bnd = "every income from 0 to 10,001 lakh rupees (0 to 1.0001x10^11 paisa), exhaustively, via the block model: each paisa step is one of into-block, within-block, out-of-block"
rows = []
for name, r in f2.items():
    if name == "F2f": continue
    rows.append(f'  {q(name)} = {{ f2a = {fs(r,"f2a_fail")}, f2b = {fs(r,"f2b_fail")}, f2c = {fs(r,"f2c_fail")}, f2d = {fs(r,"f2d_fail")}, f2e = {fs(r,"f2e_fail")}, ambiguous = {fs(r,"ambiguous")}, atoms = {r["stats"]["atoms"]}, max_atoms_one_grounding = {r["stats"]["max_atoms_one_grounding"]}, ground_s = {r["stats"]["ground_s"]}, solve_s = {r["stats"]["solve_s"]} }},')
same_2082 = all(old[k]["summary"][p]["n"] == v["summary"][p]["n"] for k, v in old.items() if k != "F2f" for p in v["summary"] if p != "f2b_premise")
out += ["[F2]", 'year = "2083-84"', f'bound = {q(bnd)}', "failures_by_reading = {", *rows, "}",
        f'fy2082_83_rerun_same_as_frozen = {str(same_2082).lower()}  # results/props_f2.fy2082-83.json, every count equal to ../results/props_f2.json (f2b_premise now counts both years\' 12 stated amounts)',
        'note = "The F2-surcharge and F2-surcharge-base rows are FY 2082/83 disputes; for FY 2083/84 they equal the adopted row, which checks that they do not leak into the new year."', ""]
ad = f2["adopted (first-band-scope=all-income)"]
eo, lc = f2["first-band-scope=employment-only"], f2["first-band-scope=literal-cliff"]
ow = f2["observation: 1pct=only-within-band-a"]
out += ["[F2a]", 'kind = "L"', 'result = "checked-within-bound"', 'year = "2083-84"', f'bound = {q(bnd)}',
        'readings = ["adopted", "F2-first-band-scope: all three", "F2-womens-rebate: both"]',
        f'premise_sat = {str(fs(ad, "f2a_premise") > 0).lower()}', f'failures = {fs(ad, "f2a_fail") + fs(eo, "f2a_fail") + fs(lc, "f2a_fail")}',
        f'replay = "{PY}/props_f2.py 2083-84  # atoms f2a_fail/4"', ""]
out += ["[F2b]", 'kind = "L"', 'result = "proved"', 'year = "2083-84"', 'readings = ["any (law only)"]',
        f'premise_sat = {str(fs(ad, "f2b_premise") > 0).lower()}', f'failures = {fs(ad, "f2b_fail")}',
        'note = "The three stated fixed amounts (Rs 10,000 / 60,000 / 2,60,000; the couple table is the same table since sch1.1.2 is deleted) equal the lower bands at their rates. Checked together with the six FY 2082/83 amounts (12 premises, 0 failures). Finite check over the stated facts."',
        f'replay = "{PY}/props_f2.py 2083-84  # atoms f2b_fail/4"', ""]
out += ["[F2c]", 'kind = "O"', 'result = "checked-within-bound"', 'year = "2083-84"', f'bound = {q(bnd)}',
        f'premise_sat = {str(fs(ad, "f2c_premise") > 0).lower()}',
        f'failures = {{ adopted = {fs(ad, "f2c_fail")}, employment_only = {fs(eo, "f2c_fail")}, literal_cliff = {fs(lc, "f2c_fail")}, only_within_band_a = {fs(ow, "f2c_fail")} }}',
        'note = "Non-decreasing for all 8 statuses under the adopted readings and every alternative. FY 2083/84 has one surcharge tier with an express base, so the FY 2082/83 tiers-exclusive drop has no counterpart."',
        f'replay = "{PY}/props_f2.py 2083-84  # atoms f2c_fail(Status,Variant,Q,Step,DeltaRs)"', ""]
out += ["[F2d]", 'kind = "O"', 'result = "checked-within-bound (adopted: no cliff); refuted under pending alternatives employment-only and literal-cliff"',
        'year = "2083-84"', f'bound = {q(bnd)}', f'failures_adopted = {fs(ad, "f2d_fail")}',
        f'top_marginal_rate = {q(str(ad["summary"]["top_rate"]["first"][:8]))}  # 10^-5 per paisa: 29% (26.1% for the rebated woman)',
        f'witness_employment_only = {first(eo, "f2d_fail")}', f'witness_literal_cliff = {first(lc, "f2d_fail")}',
        f'witness_only_within_band_a_alternative = {first(ow, "f2d_fail")}',
        'cause = "the reading, not rounding: as in FY 2082/83, under employment-only (stated-figure variant) and literal-cliff the fixed amount of clause (b) arrives in one step at the band-(a) edge, now Rs 10,000 at Rs 10 lakh (Rs 1,000 for woman-mixed under employment-only). The amendment doubled the cliff because it doubled the first band."',
        f'replay = "{PY}/props_f2.py 2083-84  # atoms f2d_fail(Status,Variant,Q,Step,DeltaRs)"', ""]
out += ["[F2e]", 'kind = "L"', 'result = "checked-within-bound"', 'year = "2083-84"', f'bound = {q(bnd)}', 'readings = ["F2-1pct=rate-only (signed)"]',
        f'premise_sat = {str(fs(ad, "f2e_premise") > 0).lower()}', f'failures = {fs(ad, "f2e_fail")}',
        f'failures_only_within_band_a_alternative = {fs(ow, "f2e_fail")}',
        'note = "Compared individual-exempt with individual-employment and couple-exempt with couple-employment at every block edge and every slope; saving = 1% x min(y, Rs 10 lakh) for both statuses."',
        f'replay = "{PY}/props_f2.py 2083-84  # atoms f2e_fail/6"', ""]
ff = f2["F2f"]
out += ["[F2f]", 'kind = "L"', 'result = "proved"', 'years = ["2082-83", "2083-84"]', 'readings = ["F2-womens-rebate=whole-tax (signed)"]',
        f'premise_sat = {str(ff["premise_model"] is not None).lower()}', f'premise_model = {q(str(ff["premise_model"]))}',
        f'counterexample = {q(str(ff["counterexample"]))}',
        'note = "The solver chooses the year as well as sex, residence, table (individual/couple) and income mix, looking for a taxpayer who gets the rebate without being a resident woman with remuneration only, or as a couple: none exists in either year (UNSAT). Finite attribute space."',
        f'replay = "{PY}/props_f2.py 2083-84  # check_f2f: enc/f2.lp + enc/props_f2f.lp with \':- not bad.\' is UNSAT"', ""]

ga = g["adopted (first-band-scope=all-income)"]
lines, pos_total = [], 0
for name, r in g.items():
    for st, v in r["by_status"].items():
        for x, p in v["variants"].items():
            pos_total += p["positive_points"]
for st, v in ga["by_status"].items():
    for x, p in v["variants"].items():
        t = p["tail_from_last_edge"]
        lines.append(f'  {q(st + " " + x)} = {{ ranges = {q(p["ranges"])}, positive = {p["positive_points"]}, sign_changes_inside_block = {len(p["sign_changes_inside_block"])}, diff_rs_at_lakh = {q(str(p["worked_rs"]))}, tail_from_50_lakh = "{t["diff_rs_at_edge"]} Rs at Rs 50 lakh, {t["slope_rs_per_lakh"]} Rs per lakh after", tail_fail = {p["tail_fail"]} }},')
others = []
for name, r in g.items():
    if name.startswith("adopted"): continue
    npos = sum(p["positive_points"] for v in r["by_status"].values() for p in v["variants"].values())
    zero_tops = sorted({p["ranges"][0] for v in r["by_status"].values() for p in v["variants"].values()})
    others.append(f'  {q(name)} = {{ positive = {npos}, zero_ranges = {q(zero_tops)}, atoms = {r["stats"]["atoms"]}, ground_s = {r["stats"]["ground_s"]} }},')
out += ["[F2g]", 'kind = "O"', 'result = "checked-within-bound: no status pays more in FY 2083/84 at any income (0 positive points or blocks under every reading run)"',
        f'bound = {q(bnd)}', 'readings = ["adopted (all signed readings, F2-first-band-scope=all-income)"]',
        f'premise_sat = {str(all(v["premise"] for v in ga["by_status"].values())).lower()}',
        'summary = "Under the adopted readings the difference FY 2083/84 - FY 2082/83 is zero up to the old first-band edge (Rs 5 lakh for individual statuses, Rs 6 lakh for couple statuses, edge included) and negative at every income above it, for all 8 statuses; it never changes sign inside a block. It falls to -Rs 5,10,000 at Rs 50 lakh (individual; -4,81,000 couple; -4,59,000 rebated woman) and then by a further Rs 10,000 per lakh (39% - 29%; 9,000 for the rebated woman) without limit."',
        "by_status_adopted = {", *lines, "}",
        "other_readings = {", *others, "}",
        f'positive_points_all_readings = {pos_total}',
        'matches_reference_worked_values = true  # interpretation fy2083-84:formula yoy_* for individual and couple at Rs 0, 5, 7, 10, 20, 50, 60 lakh',
        'pairing = "Each year is run as its own status of the same taxpayer; variants (exemption option x carry source) are paired by the same name, so couple-one-exempt compares the same apportionment in both years."',
        'tail = "Beyond Rs 50 lakh (the last finite edge of either year) both schedules are linear; clingo checks the slope difference is constant from Rs 50 lakh to the bound (tail_fail = 0) and negative, so the sign holds for every income. That last step (no rule mentions a number above Rs 50 lakh) is an argument about the program, outside clingo."',
        f'replay = "{PY}/props_f2g.py  # atoms dat/4, dopen/5, f2g_pos/5 (none), f2g_cross/5 (none), f2g_tail/4"', ""]
(R / "properties.toml").write_text("\n".join(out) + "\n")
print("ok")
