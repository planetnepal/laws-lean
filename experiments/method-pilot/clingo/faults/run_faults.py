"""Phase 2: seeded faults. For each fault touching C, F1 or F2: copy the frozen encoding to
faults/<id>/, re-encode the edited provision there, rerun cases and properties, compare with the
frozen baseline, and write results/faults.toml."""
import json, re, shutil, sys
from pathlib import Path
ARM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ARM / "tools"))
from asp import PKT, readings_text, rname
from log import Log
import run_c, props_c, run_f1, props_f1, run_f2, props_f2
from compare import norm

log = Log("faults")

def copy(fid):
    d = ARM / "faults" / fid
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(ARM / "enc", d / "enc"); shutil.copytree(ARM / "facts", d / "facts")
    return d

def edit(path, old, new, count=1):
    s = path.read_text()
    assert s.count(old) >= 1, (path, old)
    path.write_text(s.replace(old, new, count) if count else s.replace(old, new))

def cases(fn):
    return [json.loads(l) for l in (PKT / "cases" / fn).open()]

# ---------------- C ----------------
def c_files(d): return [d / "enc/c.lp", d / "facts/c_ontology.lp", d / "facts/c_lgoa.lp", d / "facts/c_laws.lp"]

def c_case_mismatches(files):
    out, cache = [], {}
    for fn in ["c-matters.jsonl", "c-functions.jsonl", "c-laws.jsonl"]:
        for c in cases(fn):
            for e in c["expected"]:
                k = json.dumps(e["readings"], sort_keys=True)
                if k not in cache: cache[k] = run_c.model(e["readings"], files=files)
                try:
                    o, _ = run_c.answer(c, cache[k][0])
                except Exception as ex:
                    o = {"unsupported": f"no answer ({type(ex).__name__})"}
                if norm(o) != norm(e["outcome"]): out.append((c["id"], e["readings"], e["outcome"], o))
    return out

def c_props(files):
    r = {}
    for name, rd in [("default", {}), ("C3-broad", {"C3-breadth": "broad"})]:
        A, st = props_c.check(rd, files=files, log=log)
        r[name] = props_c.summary(A)
    return r

def c_diff(base, new):
    d = []
    b, n = base["default"], new["default"]
    if n["C1"]["fail"] != b["C1"]["fail"]: d.append(("C1", f"no competent level for {n['C1']['fail']}"))
    if n["C1"]["rests_on_art58_alone"] != b["C1"]["rests_on_art58_alone"]: d.append(("C1", f"art58-alone set changed to {n['C1']['rests_on_art58_alone']}"))
    nb, bb = set(map(tuple, n["C2"]["witnesses"])), set(map(tuple, b["C2"]["witnesses"]))
    if nb != bb: d.append(("C2", f"new witnesses {sorted(nb - bb)}; gone {sorted(bb - nb)}"))
    if n["C3"]["witnesses"] != b["C3"]["witnesses"]: d.append(("C3", "witness set changed"))
    if n["C4"]["fail"] != b["C4"]["fail"]: d.append(("C4", f"{len(n['C4']['fail'])} holder pairs with no priority rule, e.g. {n['C4']['fail'][:2]}"))
    return d

# ---------------- F1 ----------------
def f1_case_mismatches(enc, override=None):
    out = []
    for c in cases("f1.jsonl"):
        for e in c["expected"]:
            rd = dict(e["readings"], **(override or {}))
            A, _ = run_f1.solve(c["id"], c["input"], rd, files=enc)
            o = run_f1.outcome(A[0], c["id"])[0] if A else {"unsupported": "no model"}
            if norm(o) != norm(e["outcome"]): out.append((c["id"], e["readings"], e["outcome"], o))
    return out

def f1_props(enc, rnds):
    r = {}
    for rnd in rnds:
        A, st = props_f1.check(rnd, log, enc=enc)
        r[rnd] = {"summary": props_f1.summarise(A), "sat": st["sat_by_family"],
                  "premise_families": sorted({a[0].split("@")[0] for a in A.get("f1a_premise", [])})}
    return r

# ---------------- F2 ----------------
def f2_case_mismatches(enc):
    allc = cases("f2.fy2082-83.jsonl")
    groups = {}
    for c in allc:
        for e in c["expected"]: groups.setdefault(json.dumps(e["readings"], sort_keys=True), []).append(c)
    out, amb = [], set()
    for k, cs in groups.items():
        vals, A, _ = run_f2.solve_cases(cs, json.loads(k), log, files=enc)
        amb |= {a[0] for a in A.get("ambiguous", [])}
        for c in cs:
            st = rname(c["id"])
            e = [x for x in c["expected"] if json.dumps(x["readings"], sort_keys=True) == k][0]
            o = run_f2.outcome(vals.get(st, {}))
            if st in amb: o = {"ambiguous": "two clauses give different values at this income"}
            if norm(o) != norm(e["outcome"]): out.append((c["id"], e["readings"], e["outcome"], o))
    return out

def f2_props(enc):
    A, st = props_f2.check({}, log, enc=enc)
    prem, cex = props_f2.check_f2f(log, enc=enc)
    s = props_f2.summarise(A); s["F2f_counterexample"] = cex
    return s

# ---------------- faults ----------------
def main():
    res = {}
    base_c = c_props(c_files(ARM))
    base_f1 = f1_props([ARM / "enc/f1.lp"], ["largest-remainder"])
    base_f2 = f2_props([ARM / "enc/f2.lp"])

    # C-fault-1: Schedule 5 item 22 moved into Schedule 6.
    d = copy("C-fault-1")
    edit(d / "facts/c_ontology.lp", 'item("sch5.22", sch5).', 'item("sch5.22", sch6).  % C-fault-1: moved into Schedule 6')
    res["C-fault-1"] = ("C", c_case_mismatches(c_files(d)), c_diff(base_c, c_props(c_files(d))))
    # C-fault-2: delete art58 and sch5.35.
    d = copy("C-fault-2")
    edit(d / "enc/c.lp", "in_force(art58).", "% C-fault-2: art58 deleted")
    s = (d / "facts/c_ontology.lp").read_text().splitlines()
    s = [l for l in s if '"sch5.35"' not in l]
    (d / "facts/c_ontology.lp").write_text("\n".join(s) + "\n% C-fault-2: sch5.35 deleted\n")
    res["C-fault-2"] = ("C", c_case_mismatches(c_files(d)), c_diff(base_c, c_props(c_files(d))))
    # C-fault-3: delete art57.6 and art57.7.
    d = copy("C-fault-3")
    edit(d / "enc/c.lp", "rule_in_force(art57_6). rule_in_force(art57_7).", "% C-fault-3: art57.6 and art57.7 deleted")
    res["C-fault-3"] = ("C", c_case_mismatches(c_files(d)), c_diff(base_c, c_props(c_files(d))))
    # C-fault-4: add an overlaps edge sch5.25 ~ sch6.21 to the ontology.
    d = copy("C-fault-4")
    with (d / "facts/c_ontology.lp").open("a") as f:
        f.write('edge("f4", overlaps, "sch5.25", 0, "sch6.21", 0, high).  % C-fault-4\n')
    res["C-fault-4"] = ("C", c_case_mismatches(c_files(d)), c_diff(base_c, c_props(c_files(d))))

    def f1_diff(new, base=base_f1["largest-remainder"]):
        out = []
        for k in ["f1a_fail", "f1a_fail_limbs", "f1b_fail", "f1b_negative", "f1c_fail", "f1c_ratio_fail"]:
            if new["summary"][k][0] != base["summary"][k][0]:
                out.append((k.split("_")[0].upper(), f"{k}: {new['summary'][k][0]} (baseline {base['summary'][k][0]}), e.g. {new['summary'][k][1][:2]}"))
        if new["premise_families"] != base["premise_families"]:
            out.append(("premise", f"vacuous: families with no allocation: {sorted(set(base['premise_families']) - set(new['premise_families']))}"))
        return out
    # F1-fault-1: s6.2 local 15% -> 16%.
    d = copy("F1-fault-1")
    edit(d / "enc/f1.lp", "pct(s6_2, local, 15).", "pct(s6_2, local, 16).  %* F1-fault-1 *%")
    p = f1_props([d / "enc/f1.lp"], ["largest-remainder"])["largest-remainder"]
    res["F1-fault-1"] = ("F1", f1_case_mismatches([d / "enc/f1.lp"]), f1_diff(p))
    # F1-fault-2: delete section 6A.
    d = copy("F1-fault-2")
    edit(d / "enc/f1.lp", "in_force(s6a).", "% F1-fault-2: section 6A deleted")
    p = f1_props([d / "enc/f1.lp"], ["largest-remainder"])["largest-remainder"]
    res["F1-fault-2"] = ("F1", f1_case_mismatches([d / "enc/f1.lp"]), f1_diff(p))
    # F1-fault-3: round every share down, leftover to nobody (a new F1-round value with no extra rule).
    d = copy("F1-fault-3")
    edit(d / "enc/readings_default.lp", "reading(f1_round, largest_remainder).", "reading(f1_round, floor_nobody).  %* F1-fault-3 *%")
    p = f1_props([d / "enc/f1.lp"], ["floor-nobody"])["floor-nobody"]
    res["F1-fault-3"] = ("F1", f1_case_mismatches([d / "enc/f1.lp"], override={"F1-round": "floor-nobody"}), f1_diff(p))

    def f2_diff(new, base=base_f2):
        out = []
        for k in ["f2a_fail", "f2b_fail", "f2c_fail", "f2d_fail", "f2e_fail", "ambiguous"]:
            if new[k]["n"] != base[k]["n"]:
                out.append((k.split("_")[0].upper() if k != "ambiguous" else "well-defined", f"{k}: {new[k]['n']} (baseline {base[k]['n']}), e.g. {new[k]['first'][:2]}"))
        if new["F2f_counterexample"] != base["F2f_counterexample"]: out.append(("F2F", str(new["F2f_counterexample"])))
        return out
    # F2-fault-1: clause (a) 'up to five lakh' -> 'up to fifty lakh' (individual schedule).
    d = copy("F2-fault-1")
    edit(d / "enc/f2.lp", "band(individual, a, 0, 5, 1000).", "band(individual, a, 0, 50, 1000).  %* F2-fault-1 *%")
    res["F2-fault-1"] = ("F2", f2_case_mismatches([d / "enc/f2.lp"]), f2_diff(f2_props([d / "enc/f2.lp"])))
    # F2-fault-2: clause (b) 'ten percent' -> 'one percent'.
    d = copy("F2-fault-2")
    edit(d / "enc/f2.lp", "band(individual, b, 5, 7, 10000).", "band(individual, b, 5, 7, 1000).  %* F2-fault-2 *%")
    res["F2-fault-2"] = ("F2", f2_case_mismatches([d / "enc/f2.lp"]), f2_diff(f2_props([d / "enc/f2.lp"])))
    # F2-fault-3: clause (c) 'Rs 25,000' -> 'Rs 35,000'.
    d = copy("F2-fault-3")
    edit(d / "enc/f2.lp", "stated(individual, c, 25000).", "stated(individual, c, 35000).  %* F2-fault-3 *%")
    res["F2-fault-3"] = ("F2", f2_case_mismatches([d / "enc/f2.lp"]), f2_diff(f2_props([d / "enc/f2.lp"])))
    # F2-fault-4: delete the proviso to sch1.1.1(a) (individual schedule; the couple proviso stays).
    d = copy("F2-fault-4")
    edit(d / "enc/f2.lp", "exempt_eff(St, yes) :- exempt_opt(St, yes), in_force(proviso_a).",
         "exempt_eff(St, yes) :- exempt_opt(St, yes), in_force(proviso_a), status(St, couple).  %* F2-fault-4: individual proviso deleted *%")
    res["F2-fault-4"] = ("F2", f2_case_mismatches([d / "enc/f2.lp"]), f2_diff(f2_props([d / "enc/f2.lp"])))

    out = ["# Seeded faults (phase 2), clingo arm. Each fault re-encoded in faults/<id>/ (copies of enc/ and facts/).",
           "# detected = any property result changed against the frozen baseline, or any expected case no longer matched.",
           "# Replay: .venv/bin/python experiments/method-pilot/clingo/faults/run_faults.py", ""]
    for fid, (sl, mm, pd) in res.items():
        props = sorted({p for p, _ in pd})
        out += [f"[{fid}]", f'slice = "{sl}"', f"detected = {str(bool(mm or pd)).lower()}",
                f"detected_by_property = {json.dumps(props)}",
                f"property_witness = {json.dumps([w for _, w in pd][:4])}",
                f"cases_mismatching = {len(mm)}",
                f"case_witness = {json.dumps([f'{i} {r}: expected {e}, got {o}' for i, r, e, o in mm[:3]], ensure_ascii=False)}", ""]
        log(f"{fid}: detected={bool(mm or pd)} props={props} cases={len(mm)}")
    (ARM / "results" / "faults.toml").write_text("\n".join(out) + "\n")
    log("DONE")

if __name__ == "__main__":
    main()
