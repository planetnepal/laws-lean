"""Check F2a-F2f (per fiscal year) with clingo over every income up to (qmax+1) lakh, per reading."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asp import ARM, run, readings_text, py
from run_f2 import status_facts
from log import Log

STATUSES = [("individual-employment", "individual", "none"), ("individual-other", "individual", "none"),
            ("individual-exempt", "individual", "all"), ("woman-remuneration", "individual", "none"),
            ("woman-mixed", "individual", "none"), ("couple-employment", "couple", "none"),
            ("couple-exempt", "couple", "all"), ("couple-one-exempt", "couple", "one spouse")]
PAIRS = {"individual-exempt": "individual-employment", "couple-exempt": "couple-employment"}
SHOW = {"f2a_premise", "f2a_fail", "f2b_premise", "f2b_fail", "f2c_premise", "f2c_fail", "f2d_fail",
        "f2e_premise", "f2e_fail", "top_rate", "ambiguous", "rebate_not_exact"}

def st_name(s): return s.replace("-", "_")

def check(readings, log, enc=(ARM / "enc/f2.lp",), qmax=10000, statuses=STATUSES, year="2083-84"):
    A, tot = {}, {"atoms": 0, "ground_s": 0.0, "solve_s": 0.0, "max_atoms_one_grounding": 0}
    groups = [[s] for s in statuses if s[0] not in PAIRS and s[0] not in PAIRS.values()]
    groups += [[s for s in statuses if s[0] in (e, l)] for e, l in PAIRS.items()]
    for g in groups:
        facts = []
        for status, sched, ex in g:
            facts += status_facts(st_name(status), status, sched, ex, year)
        for e, l in PAIRS.items():
            if any(s[0] == e for s in g):
                facts.append(f"pair({st_name(e)}, {st_name(l)}).")
        ms, st = run(list(enc) + [ARM / "enc/props_f2.lp"], readings_text(readings) + "\n".join(facts) + "\n",
                     shows=SHOW, args=[f"-c qmax={qmax}"], timeout=120)
        log(f"F2 props FY {year} readings={readings or 'default'} statuses={[s[0] for s in g]} atoms={st['atoms']} ground={st['ground_s']}s solve={st['solve_s']}s")
        tot["atoms"] += st["atoms"]; tot["ground_s"] = round(tot["ground_s"] + st["ground_s"], 3)
        tot["solve_s"] = round(tot["solve_s"] + st["solve_s"], 3)
        tot["max_atoms_one_grounding"] = max(tot["max_atoms_one_grounding"], st["atoms"])
        for s in ms[0]:
            A.setdefault(s.name, []).append(tuple(py(a) for a in s.arguments))
    return A, tot

def check_f2f(log, enc=(ARM / "enc/f2.lp",)):
    files = list(enc) + [ARM / "enc/props_f2f.lp"]
    base = readings_text({}) + "pt(0, at). block(0).\n"
    prem, st1 = run(files, base + ":- not rebate_eligible(t).\n", shows={"rebate_eligible", "female", "resident", "other_blocks", "sched"})
    cex, st2 = run(files, base + ":- not bad.\n", shows={"rebate_eligible", "female", "resident", "other_blocks", "sched", "bad"})
    log(f"F2f premise models={len(prem)} counterexample models={len(cex)} atoms={st1['atoms']}/{st2['atoms']}")
    return ([str(s) for s in prem[0]] if prem else None), ([str(s) for s in cex[0]] if cex else None)

def summarise(A):
    out = {}
    for k in sorted(SHOW):
        v = sorted(set(A.get(k, [])), key=str)
        out[k] = {"n": len(v), "first": [list(map(str, x)) for x in sorted(v, key=str)[:6]]}
    return out

# The F2-surcharge and F2-surcharge-base disputes name FY 2082/83 clauses only; for FY 2083/84
# their rows must equal the adopted row (a check that the dispute does not leak across years).
READINGS = [("adopted (first-band-scope=all-income)", {}),
            ("first-band-scope=employment-only", {"F2-first-band-scope": "employment-only"}),
            ("first-band-scope=literal-cliff", {"F2-first-band-scope": "literal-cliff"}),
            ("womens-rebate=exclude-1pct", {"F2-womens-rebate": "exclude-1pct"}),
            ("observation: surcharge=percentage-points", {"F2-surcharge": "percentage-points"}),
            ("observation: surcharge-base=whole-d-band", {"F2-surcharge-base": "whole-d-band"}),
            ("observation: surcharge-base=tiers-exclusive", {"F2-surcharge-base": "tiers-exclusive"}),
            ("observation: 1pct=only-within-band-a", {"F2-1pct": "only-within-band-a"})]

if __name__ == "__main__":
    year = sys.argv[1] if sys.argv[1:] else "2083-84"
    log = Log(f"f2-props-{year}")
    res = {}
    for name, rd in READINGS:
        A, st = check(rd, log, year=year)
        res[name] = {"readings": rd, "stats": st, "summary": summarise(A)}
        s = res[name]["summary"]
        log(f"{name}: " + ", ".join(f"{k}={v['n']}" for k, v in s.items()))
    prem, cex = check_f2f(log)
    res["F2f"] = {"premise_model": prem, "counterexample": cex}
    (ARM / "results" / f"props_f2.fy{year}.json").write_text(json.dumps(res, indent=1, default=str))
