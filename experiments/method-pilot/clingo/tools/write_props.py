"""Write results/properties.toml from results/props_{c,f1,f2}.json (produced by the props_* scripts)."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "results"
c = json.loads((R / "props_c.json").read_text())
f1 = json.loads((R / "props_f1.json").read_text())
f2 = json.loads((R / "props_f2.json").read_text())
PY = ".venv/bin/python experiments/method-pilot/clingo/tools"

def q(s): return json.dumps(s, ensure_ascii=False)
def arr(xs): return "[" + ", ".join(q(str(x)) for x in xs) + "]"

out = ["# Property results, clingo arm (FY 2082/83). Result classes: proved | refuted | checked-within-bound | timeout-unknown | not-attempted.",
       "# Every check first shows its premise is satisfiable (premise_sat). Replay commands run from the repo root.",
       "# 'proved' for C means exhaustive over the finite universe (118 ontology items, 297 LGOA functions, 2 synthetic unlisted subjects).", ""]

cd, cb = c["default"]["summary"], c["C3-broad"]["summary"]
out += ["[C1]", 'kind = "L"', 'result = "proved"', 'readings = ["C-residual=R1", "C-excl=A"]',
        f'premise_sat = {str(cd["C1"]["premise"]).lower()}',
        f'failures = {arr(cd["C1"]["fail"])}',
        f'rests_on_art58_alone = {arr(cd["C1"]["rests_on_art58_alone"])}',
        'note = "No ontology item depends on art58/sch5.35 alone (R1); only the two synthetic unlisted subjects do. sch5.35 is the residual rule itself (an item of Schedule 5)."',
        f'replay = "{PY}/props_c.py  # atoms c1_fail/1 (none), c1_residual_only/1"',
        f'grounding = {q(str(c["default"]["stats"]))}', ""]
w = cd["C2"]["witnesses"]
out += ["[C2]", 'kind = "L"', 'result = "refuted"', 'readings = ["C-excl-excl=gap (signed)", "any"]',
        f'premise_sat = {str(cd["C2"]["premise"]).lower()}',
        f'witness_pairs = {len(w)}', f'witness_edges = {len(cd["C2"]["edges"])}',
        f'witnesses = {arr([f"{a}~{b}" for a, b in w])}',
        'cause = "the law: the Constitution names the same or overlapping matters in two exclusive lists (e.g. health services sch5.16/sch6.9, edge e021). The 95 edges are exactly the ontology edges marked property_impact=C2."',
        f'replay = "{PY}/props_c.py  # atoms c2_fail(Edge,Kind,Item1,Item2,Confidence)"', ""]
out += ["[C3]", 'kind = "L"', 'result = "refuted"', 'readings = ["C3-breadth=narrow", "C3-breadth=broad"]',
        f'premise_sat = {str(cd["C3"]["premise"]).lower()}',
        f'witnesses_narrow = {arr(cd["C3"]["witnesses"])}', f'n_narrow = {len(cd["C3"]["witnesses"])}',
        f'witnesses_broad = {arr(cb["C3"]["witnesses"])}', f'n_broad = {len(cb["C3"]["witnesses"])}',
        'note = "Coverage is curated data (signed reading A, reader B, heading items); clingo derives the property and the explanation why_uncovered/2 (reader reason, or heading with no Schedule 8/9 item). Narrow = A plus B witnesses (a narrow reading cannot cover what the broad one leaves uncovered)."',
        'cause = "the law (LGOA s11 assigns functions beyond Schedules 8 and 9); each witness goes to the reviewer"',
        f'replay = "{PY}/props_c.py  # atoms c3_fail/1, why_uncovered/2"', ""]
out += ["[C4]", 'kind = "L"', 'result = "proved"', 'readings = ["C-excl-excl=gap", "C-excl-conc=concurrent-operates"]',
        f'premise_sat = {str(cd["C4"]["premise"]).lower()}',
        f'concurrent_holder_pairs = {cd["C4"]["holder_pairs"]}', f'failures = {arr(cd["C4"]["fail"])}',
        f'no_priority_rule_exclusive_pairs = {cd["C4"]["no_rule_excl_excl_pairs"]}',
        'note = "Every pair of holders of a Schedule 7 or 9 item is settled by art57.6 or art57.7. Separately reported, not a C4 failure: the C2 pairs (two exclusive lists) have no priority rule at all (C-excl-excl = gap)."',
        f'replay = "{PY}/props_c.py  # atoms c4_fail/3 (none), c4_no_rule_excl_excl/2"', ""]

lr, hk, tf, dd = f1["largest-remainder"], f1["holder-keeps"], f1["truncate-to-federation"], f1["d-act-silent"]
ds = f1["d-act-silent-monotone-search"]
bound = "pools 0..1000 and 9990..10010 paisa for 8 families (s5.2, s6.2, s6a.2, s7.2, s7.2 with three unit configurations, s5.1.a proviso), 8,176 allocations; plus F1a on pools 10^12, 10^14, 10^14+1, 1000003, 10^15-1 in limb arithmetic"
def n(x, k): return x["summary"][k][0]
out += ["[F1a]", 'kind = "L"', 'result = "checked-within-bound"', f'bound = {q(bound)}',
        'readings = ["F1-round=largest-remainder", "F1-round=holder-keeps", "F1-round=D-act-silent"]',
        f'premise_sat = {str(n(lr, "f1a_premise") > 0).lower()}',
        f'failures = {{ largest_remainder = {n(lr, "f1a_fail")}, holder_keeps = {n(hk, "f1a_fail")}, d_act_silent = {n(dd, "f1a_fail")}, truncate_to_federation = {n(tf, "f1a_fail")}, big_pools_limbs_lr = {n(f1["largest-remainder-big-pools"], "f1a_fail_limbs")}, big_pools_limbs_hk = {n(f1["holder-keeps-big-pools"], "f1a_fail_limbs")} }}',
        'note = "truncate-to-federation fails on s5.2 and s6a (no federation share to take the leftover), as the interpretation says; it is not a defect of the law. Beyond the bound the shares are periodic in the pool modulo 100*W (shares grow by exact amounts), so the bound covers a full period of every family; that argument is outside clingo."',
        f'replay = "{PY}/props_f1.py  # atoms f1a_fail/3, f1a_fail_limbs/1"', ""]
out += ["[F1b]", 'kind = "L"', 'result = "checked-within-bound (largest-remainder); refuted (holder-keeps, truncate-to-federation, D-act-silent class)"', f'bound = {q(bound)}',
        f'failures = {{ largest_remainder = {n(lr, "f1b_fail")}, holder_keeps = {n(hk, "f1b_fail")}, d_act_silent_class = {n(dd, "f1b_fail")}, negative_shares = {n(lr, "f1b_negative") + n(hk, "f1b_negative")} }}',
        f'witness_holder_keeps = {q(str(hk["summary"]["f1b_fail"][1][:3]))}',
        f'witness_d_act_silent = {q(str(ds["summary"]["f1b_fail"][1][:3]))}',
        'cause = "rounding convention, not the law: under holder-keeps the federation gets 15 at pool 19 and 14 at pool 20 under s6.2 (refuted by convention, as the interpretation anticipates). Under D-act-silent the solver finds lawful allocations that are not monotone (e.g. s5.2 province 1 at pool 1, 0 at pool 2); the Act does not require a monotone rule."',
        f'replay = "{PY}/props_f1.py  # D witness: the run with \':- not viol.\' returns a model containing f1b_fail/5"', ""]
out += ["[F1c]", 'kind = "L"', 'result = "checked-within-bound (largest-remainder, D-act-silent); refuted (holder-keeps, truncate-to-federation)"', f'bound = {q(bound)}',
        f'failures = {{ largest_remainder = {n(lr, "f1c_fail")}, holder_keeps = {n(hk, "f1c_fail")}, d_act_silent = {n(dd, "f1c_fail")}, ratio_sums_not_100 = {n(lr, "f1c_ratio_fail")} }}',
        f'witness_holder_keeps = {q(str(hk["summary"]["f1c_fail"][1][:3]))}',
        'note = "Checked as |share*Den - pool*Num| < Den against the one-stage exact share (for s7 units: pct*w / (100*W)); the stated ratios 70/15/15, 60/40, 50/25/25 sum to 100."',
        'cause = "rounding convention (holder-keeps keeps up to 2 leftover paisa at the holder)"',
        f'replay = "{PY}/props_f1.py  # atoms f1c_fail/5, f1c_ratio_fail/2"', ""]

ad = f2["adopted (first-band-scope=all-income)"]
def fs(r, k): return r["summary"][k]["n"]
bnd2 = "every income from 0 to 10,001 lakh rupees (0 to 1.0001x10^11 paisa), exhaustively, via the block model: each paisa step is one of into-block, within-block, out-of-block"
rd_lines = []
for name, r in f2.items():
    if name == "F2f": continue
    rd_lines.append(f'  {q(name)} = {{ f2a = {fs(r,"f2a_fail")}, f2b = {fs(r,"f2b_fail")}, f2c = {fs(r,"f2c_fail")}, f2d = {fs(r,"f2d_fail")}, f2e = {fs(r,"f2e_fail")}, ambiguous = {fs(r,"ambiguous")}, atoms = {r["stats"]["atoms"]}, ground_s = {r["stats"]["ground_s"]} }},')
out += ["[F2]", f'bound = {q(bnd2)}', "failures_by_reading = {", *rd_lines, "}", ""]
out += ["[F2a]", 'kind = "L"', 'result = "checked-within-bound"', f'bound = {q(bnd2)}', 'readings = ["adopted", "F2-first-band-scope: all three", "F2-womens-rebate: both"]',
        f'premise_sat = {str(fs(ad, "f2a_premise") > 0).lower()}', 'failures = 0',
        f'replay = "{PY}/props_f2.py  # atoms f2a_fail/4"', ""]
out += ["[F2b]", 'kind = "L"', 'result = "proved"', 'readings = ["any (law only)"]', f'premise_sat = {str(fs(ad, "f2b_premise") > 0).lower()}', 'failures = 0',
        'note = "All six stated fixed amounts (Rs 5,000/25,000/85,000 individual; 6,000/26,000/86,000 couple) equal the lower bands at their rates. Finite check over the stated facts."',
        f'replay = "{PY}/props_f2.py  # atoms f2b_fail/4"', ""]
eo = f2["first-band-scope=employment-only"]; lc = f2["first-band-scope=literal-cliff"]
wd = f2["observation: surcharge-base=whole-d-band"]; te = f2["observation: surcharge-base=tiers-exclusive"]
out += ["[F2c]", 'kind = "O"', 'result = "checked-within-bound"', f'bound = {q(bnd2)}', 'years = ["2082-83"]  # 2083-84 withheld',
        f'premise_sat = {str(fs(ad, "f2c_premise") > 0).lower()}',
        f'failures_adopted = {fs(ad, "f2c_fail")}',
        f'failures_tiers_exclusive_alternative = {fs(te, "f2c_fail")}',
        f'witness_tiers_exclusive = {q(str(te["summary"]["f2c_fail"]["first"][:2]))}',
        'note = "Non-decreasing for all 8 statuses under the adopted readings and under every pending alternative. The signed-away tiers-exclusive alternative drops Rs 180,000 just above Rs 50 lakh, as the interpretation says."',
        f'replay = "{PY}/props_f2.py  # atoms f2c_fail(Status,Variant,Q,Step,DeltaRs)"', ""]
out += ["[F2d]", 'kind = "O"', 'result = "checked-within-bound (adopted: no cliff); refuted under pending alternatives employment-only and literal-cliff"', f'bound = {q(bnd2)}',
        f'failures_adopted = {fs(ad, "f2d_fail")}',
        f'witness_employment_only = {q(str(eo["summary"]["f2d_fail"]["first"]))}',
        f'witness_literal_cliff = {q(str(lc["summary"]["f2d_fail"]["first"]))}',
        f'witness_whole_d_band_alternative = {q(str(wd["summary"]["f2d_fail"]["first"][:2]))}',
        'cause = "the reading, not rounding: under employment-only (stated-figure variant) and literal-cliff the fixed Rs 5,000 in clause (b) arrives in one step at Rs 5 lakh for non-employment income (Rs 5,000 for individual-other, Rs 1,000 for woman-mixed under employment-only). The signed-away whole-d-band alternative gives the Rs 60,000 / 54,000 cliff at Rs 20 lakh."',
        f'replay = "{PY}/props_f2.py  # atoms f2d_fail(Status,Variant,Q,Step,DeltaRs)"', ""]
ow = f2["observation: 1pct=only-within-band-a"]
out += ["[F2e]", 'kind = "L"', 'result = "checked-within-bound"', f'bound = {q(bnd2)}', 'readings = ["F2-1pct=rate-only (signed)"]',
        f'premise_sat = {str(fs(ad, "f2e_premise") > 0).lower()}', f'failures = {fs(ad, "f2e_fail")}',
        f'failures_only_within_band_a_alternative = {fs(ow, "f2e_fail")}',
        'note = "Compared individual-exempt with individual-employment and couple-exempt with couple-employment at every block edge and every slope."',
        f'replay = "{PY}/props_f2.py  # atoms f2e_fail/6"', ""]
ff = f2["F2f"]
out += ["[F2f]", 'kind = "L"', 'result = "proved"', 'readings = ["F2-womens-rebate=whole-tax (signed)"]',
        f'premise_sat = {str(ff["premise_model"] is not None).lower()}', f'premise_model = {q(str(ff["premise_model"]))}',
        f'counterexample = {q(str(ff["counterexample"]))}',
        'note = "The solver searches every combination of sex, residence, schedule (individual/couple) and income mix for a taxpayer who gets the rebate without being a resident woman with remuneration only: none exists (UNSAT). Finite attribute space."',
        f'replay = "{PY}/props_f2.py  # check_f2f: program enc/f2.lp + enc/props_f2f.lp with \':- not bad.\' is UNSAT"', ""]
out += ["[F2g]", 'result = "not-attempted"', 'reason = "needs FY 2083/84, withheld until every arm freezes"', ""]
(R / "properties.toml").write_text("\n".join(out) + "\n")
print("ok")
