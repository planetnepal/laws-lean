"""Check C1-C4 with clingo (enc/c.lp) under each reading that matters; write results/props_c.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asp import ARM, run, readings_text, py
from log import Log

FILES = [ARM / "enc/c.lp", ARM / "facts/c_ontology.lp", ARM / "facts/c_lgoa.lp", ARM / "facts/c_laws.lp"]
SHOW = {"c1_premise", "c1_fail", "c1_residual_only", "c1_residual_item", "c2_premise", "c2_fail", "c3_premise",
        "c3_fail", "c4_premise", "c4_fail", "c4_no_rule_excl_excl", "why_uncovered", "holders", "settled"}

def check(readings, files=FILES, log=None):
    ms, st = run(files, readings_text(readings), shows=SHOW)
    A = {}
    for s in ms[0]:
        A.setdefault(s.name, []).append(tuple(py(a) for a in s.arguments))
    if log: log(f"C props readings={readings or 'default'} atoms={st['atoms']} ground={st['ground_s']}s solve={st['solve_s']}s")
    return A, st

def summary(A):
    return {
        "C1": {"premise": bool(A.get("c1_premise")), "fail": sorted(a[0] for a in A.get("c1_fail", [])),
               "rests_on_art58_alone": sorted(a[0] for a in A.get("c1_residual_only", [])),
               "residual_item": sorted(a[0] for a in A.get("c1_residual_item", []))},
        "C2": {"premise": bool(A.get("c2_premise")),
               "witnesses": sorted({(a[2], a[3]) for a in A.get("c2_fail", [])}),
               "edges": sorted(A.get("c2_fail", []))},
        "C3": {"premise": bool(A.get("c3_premise")), "witnesses": sorted(a[0] for a in A.get("c3_fail", []))},
        "C4": {"premise": bool(A.get("c4_premise")), "holder_pairs": len(A.get("holders", [])) // 2,
               "fail": sorted(A.get("c4_fail", [])),
               "no_rule_excl_excl_pairs": len(A.get("c4_no_rule_excl_excl", []))},
    }

if __name__ == "__main__":
    log = Log("c-props")
    res = {}
    for name, rd in [("default", {}), ("C3-broad", {"C3-breadth": "broad"})]:
        A, st = check(rd, log=log)
        res[name] = {"stats": st, "summary": summary(A)}
    (ARM / "results" / "props_c.json").write_text(json.dumps(res, indent=1, default=str))
    s = res["default"]["summary"]
    log(f"C1 fail={s['C1']['fail']} art58-alone={s['C1']['rests_on_art58_alone']}")
    log(f"C2 witnesses={len(s['C2']['witnesses'])} edges={len(s['C2']['edges'])}")
    log(f"C3 narrow={len(s['C3']['witnesses'])} broad={len(res['C3-broad']['summary']['C3']['witnesses'])}")
    log(f"C4 fail={s['C4']['fail']} holder pairs={s['C4']['holder_pairs']} excl-excl no-rule={s['C4']['no_rule_excl_excl_pairs']}")
