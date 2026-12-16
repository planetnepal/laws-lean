"""Answer slice C cases with the clingo encoding (enc/c.lp). Writes results/answers.c.jsonl."""
import json, re, sys, time
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from asp import ARM, PKT, run, readings_text, py, rname
from log import Log

FILES = [ARM / "enc/c.lp", ARM / "facts/c_ontology.lp", ARM / "facts/c_lgoa.lp", ARM / "facts/c_laws.lp"]
PENDING = {"C2-dup": ["local-scale-exclusive", "by-constitutional-matter", "concurrent-prevails"],
           "C2-s11.7": ["read-down", "delegated-legislation", "invalid-pro-tanto"],
           "C3-breadth": ["narrow", "broad"]}
LEVEL_ORDER = {"federation": 0, "province": 1, "local": 2}

def natkey(i):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", i)]

VERDICT = {"valid": {"law": "valid"}, "invalid": {"law": "invalid"},
           "void_pro_tanto": {"law": "invalid to the extent of the conflict"},
           "no_rule": {"law": "no rule settles the conflict"},
           "unsettled": {"unsettled": "depends on where the split between the levels is drawn"}}

def model(readings, files=FILES, log=None):
    ms, st = run(files, readings_text(readings))
    if log: log(f"C ground readings={readings or 'default'} atoms={st['atoms']} ground={st['ground_s']}s solve={st['solve_s']}s")
    A = {}
    for s in ms[0]:
        A.setdefault(s.name, []).append(tuple(py(a) for a in s.arguments))
    return A, st

def answer(case, A):
    i = case["input"]
    if "matter" in i:
        m, L = i["matter"], i["level"]
        g = [a for a in A.get("grant", []) if a[0] == L and a[1] == m]
        if g:
            ys = sorted({a[2] for a in A.get("yields_to", []) if a[0] == L and a[1] == m}, key=LEVEL_ORDER.get)
            return {"power_from_this_item": True, "kind": g[0][2], "yields_to": ys}, "grant from " + g[0][3]
        ov = sorted({a[2] for a in A.get("overlap_power", []) if a[0] == m and a[1] == L})  # plain string order, as the case files list them
        return {"power_from_this_item": False, "overlapping_items_that_give_power": ov}, ""
    if "function" in i:
        f = i["function"]
        cov = any(a[0] == f for a in A.get("covered", []))
        why = [a[1] for a in A.get("covered_by", []) if a[0] == f] if cov else \
              [a[1] for a in A.get("why_uncovered", []) if a[0] == f]
        return {"covered": cov}, ("covered by " if cov else "uncovered: ") + ", ".join(map(str, why))
    if "enacted_by" in i:
        w = rname(case["id"])
        v = [a[1] for a in A.get("verdict", []) if a[0] == w]
        why = sorted(f"{a[1]}:{a[2]}" for a in A.get("why", []) if a[0] == w)
        return VERDICT[v[0]], "; ".join(why)
    raise ValueError(case["id"])

def main():
    log = Log("c-cases")
    out, cache = [], {}
    t0 = time.time()
    for fn in ["c-matters.jsonl", "c-functions.jsonl", "c-laws.jsonl"]:
        for line in (PKT / "cases" / fn).open():
            case = json.loads(line)
            for e in case["expected"]:
                key = json.dumps(e["readings"], sort_keys=True)
                if key not in cache:
                    cache[key] = model(e["readings"], log=log)
                outc, note = answer(case, cache[key][0])
                # reading-independent entries: check every alternative of every pending dispute
                if not e["readings"]:
                    alts = []
                    for d, vs in PENDING.items():
                        for v in vs:
                            k2 = json.dumps({d: v}, sort_keys=True)
                            if k2 not in cache:
                                cache[k2] = model({d: v}, log=log)
                            o2, _ = answer(case, cache[k2][0])
                            if o2 != outc:
                                alts.append(f"{d}={v} gives {json.dumps(o2)}")
                    if alts:
                        note += " | differs under: " + "; ".join(alts)
                out.append({"id": case["id"], "readings": e["readings"], "outcome": outc, "note": note})
    (ARM / "results" / "answers.c.jsonl").write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out))
    log(f"C answers: {len(out)} entries, {round(time.time()-t0,2)}s; distinct groundings {len(cache)}")

if __name__ == "__main__":
    main()
