"""Check F1a-F1c with clingo over a bounded pool range, per F1-round convention."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asp import ARM, run, readings_text, py
from run_f1 import case_facts
from log import Log

FAMILIES = {
    "s5.2": {"provision": "s5.2"}, "s6.2": {"provision": "s6.2"}, "s6a.2": {"provision": "s6a.2"},
    "s7.2": {"provision": "s7.2"},
    "s7.2-units-3-1": {"provision": "s7.2", "affected_provinces": {"P1": 1}, "affected_locals": {"M1": 3, "M2": 1}},
    "s7.2-units-1-1-1": {"provision": "s7.2", "affected_provinces": {"P1": 1}, "affected_locals": {"M1": 1, "M2": 1, "M3": 1}},
    "s7.2-prov-2-1": {"provision": "s7.2", "affected_provinces": {"P1": 2, "P2": 1}, "affected_locals": {"M1": 1, "M2": 1}},
    "s5.1.a.proviso1": {"provision": "s5.1.a.proviso1"},
}
POOLS = list(range(0, 1001)) + list(range(9990, 10011))
BIG = [10**12, 10**14, 10**14 + 1, 1000003, 999999999999999]
SHOW = {"f1a_fail_limbs", "f1a_fail", "f1a_premise", "f1b_fail", "f1b_negative", "f1c_fail", "f1c_ratio_fail", "unsettled_no_unit"}

def facts(fams=FAMILIES, pools=POOLS):
    out = []
    for f, inp in fams.items():
        for p in pools:
            cid = f"{f}@{p}"
            out.append(case_facts(cid, dict(inp, pool=p)))
            out.append(f'fam({json.dumps(cid)}, "{f}", {p if p < 10**8 else "big"}).')
            if p + 1 in pools:
                out.append(f'next({json.dumps(cid)}, {json.dumps(f"{f}@{p+1}")}).')
    return "\n".join(out) + "\n"

def check_one(rnd, fams, log, enc, find_violation, pools=POOLS):
    extra = readings_text({"F1-round": rnd}) + facts(fams, pools)
    files = list(enc) + [ARM / "enc/props_f1.lp"]
    if find_violation:  # D-act-silent: search the lawful class for a violating allocation
        extra += "viol :- f1b_fail(_,_,_,_,_).\n:- not viol.\n"
    ms, st = run(files, extra, shows=SHOW, timeout=120)
    log(f"F1 props F1-round={rnd} fams={list(fams)} find_violation={find_violation} atoms={st['atoms']} ground={st['ground_s']}s solve={st['solve_s']}s models={len(ms)}")
    A = {}
    if ms:
        for s_ in ms[0]:
            A.setdefault(s_.name, []).append(tuple(py(a) for a in s_.arguments))
    return A, st, bool(ms)

def check(rnd, log, enc=(ARM / "enc/f1.lp",), find_violation=False, fams=FAMILIES, pools=POOLS):
    """One grounding per family; merged atoms and summed stats."""
    A, tot, sat = {}, {"atoms": 0, "ground_s": 0.0, "solve_s": 0.0, "max_atoms_one_grounding": 0}, {}
    for f, inp in fams.items():
        a, st, ok = check_one(rnd, {f: inp}, log, enc, find_violation, pools)
        sat[f] = ok
        for k, v in a.items(): A.setdefault(k, []).extend(v)
        tot["atoms"] += st["atoms"]; tot["ground_s"] += st["ground_s"]; tot["solve_s"] += st["solve_s"]
        tot["max_atoms_one_grounding"] = max(tot["max_atoms_one_grounding"], st["atoms"])
    tot["sat_by_family"] = sat
    return A, tot

def summarise(A):
    return {k: (len(A.get(k, [])), A.get(k, [])[:3]) for k in ["f1a_premise", "f1a_fail_limbs", "f1a_fail", "f1b_negative", "f1b_fail", "f1c_fail", "f1c_ratio_fail"]}

if __name__ == "__main__":
    log = Log("f1-props")
    res = {}
    for rnd in ["largest-remainder", "holder-keeps", "truncate-to-federation", "d-act-silent"]:
        A, st = check(rnd, log)
        res[rnd] = {"stats": st, "summary": summarise(A)}
        log(f"{rnd}: {json.dumps(res[rnd]['summary'])[:1500]}")
    for rnd in ["largest-remainder", "holder-keeps"]:
        A, st = check(rnd, log, pools=BIG)
        res[rnd + "-big-pools"] = {"stats": st, "summary": summarise(A)}
        log(f"{rnd} big pools {BIG}: {json.dumps(res[rnd + '-big-pools']['summary'])[:600]}")
    A, st = check("d-act-silent", log, find_violation=True)
    res["d-act-silent-monotone-search"] = {"stats": st, "summary": summarise(A)}
    log(f"D search: sat={st['sat_by_family']} {json.dumps(res['d-act-silent-monotone-search']['summary'])[:1500]}")
    (ARM / "results" / "props_f1.json").write_text(json.dumps(res, indent=1, default=str))
