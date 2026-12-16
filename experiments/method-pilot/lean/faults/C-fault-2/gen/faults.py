#!/usr/bin/env python3
"""Phase 2: seeded faults. For each fault, copy the frozen encoding (no .lake, no faults/) to
faults/<id>/, re-encode the edited provision (the edits below), rebuild the library (every
property theorem is re-checked) and the executable, rerun every case, and record what failed.

Usage: python3 -I gen/faults.py <packet-dir> <arm-dir> [fault-id ...]
The log path is printed on the first line.
"""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

packet, arm = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
only = sys.argv[3:]
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
logp = os.path.join(arm, "runs", f"faults-{stamp}.log")
logf = open(logp, "w")


def log(msg):
    line = f"{datetime.datetime.now(datetime.timezone.utc).strftime('%FT%TZ')} {msg}"
    print(line, flush=True)
    logf.write(line + "\n")
    logf.flush()


print(f"log: {logp}", flush=True)


def sub(path, old, new, count=1):
    s = open(path).read()
    assert old in s, (path, old[:80])
    s = s.replace(old, new, count)
    open(path, "w").write(s)


# ---------------------------------------------------------------- the re-encodings
def c_fault_1(d):
    # sch5.22 (citizenship, passport, visa, immigration) moved into Schedule 6: art57.2 now vests
    # it in the provinces.  The item keeps its name (the cases refer to it), its listing moves.
    m = f"{d}/LawsLean/C/Model.lean"
    sub(m, "def levelsOf (i : It) : List Level := schedLevels i.s\ndef kindOf (i : It) : ListKind := schedKind i.s",
        "/-- C-fault-1: sch5.22 is listed in Schedule 6 -/\ndef schedOf (i : It) : Nat := if i = ⟨5, 22⟩ then 6 else i.s\n"
        "def levelsOf (i : It) : List Level := schedLevels (schedOf i)\ndef kindOf (i : It) : ListKind := schedKind (schedOf i)")
    sub(f"{d}/LawsLean/C/Data.lean", '{ id := ⟨5, 22⟩, levels := [.fed]', '{ id := ⟨5, 22⟩, levels := [.prov]')
    p = f"{d}/LawsLean/C/Props.lean"
    sub(p, "nodes.all (fun n => n.levels == schedLevels n.id.s)", "nodes.all (fun n => n.levels == levelsOf n.id)")
    sub(p, "(items.filter (·.s == s)).length) = [35, 21, 25, 22, 15]", "(items.filter (schedOf · == s)).length) = [34, 22, 25, 22, 15]")


def c_fault_2(d):
    # art58 and sch5.35 deleted: no residual rule; the sch5.35 node goes from the ontology.
    sub(f"{d}/LawsLean/C/Model.lean", '| .unlisted => .exc (.leaf []) (.leaf [⟨"art58", l == .fed, true⟩])',
        '| .unlisted => .exc (.leaf []) (.leaf [])   -- C-fault-2: art58 deleted')
    s = open(f"{d}/LawsLean/C/Data.lean").read()
    s = re.sub(r"  \{ id := ⟨5, 35⟩[^\n]*\n", "", s)
    open(f"{d}/LawsLean/C/Data.lean", "w").write(s)
    sub(f"{d}/LawsLean/C/Props.lean", "= [35, 21, 25, 22, 15]", "= [34, 21, 25, 22, 15]")


def c_fault_3(d):
    # art57(6) and 57(7) deleted: no priority rule on concurrent matters.
    m = f"{d}/LawsLean/C/Model.lean"
    s = open(m).read()
    s = re.sub(r"def priorityTerm \(i : It\) \(a b : Level\) : DTerm Level :=\n  \.leaf \[.*?\]\n",
               "def priorityTerm (i : It) (a b : Level) : DTerm Level :=\n  .leaf []   -- C-fault-3: art57.6, art57.7 deleted\n",
               s, flags=re.S)
    s = s.replace("""   (.exc (.leaf [⟨if o.level == .fed || l == .fed then "art57.6" else "art57.7",
                  kind == .conc && sharedConc && o.level != l, higher⟩])
         (.leaf""", """   (.exc (.leaf [])   -- C-fault-3: art57.6, art57.7 deleted
         (.leaf""")
    open(m, "w").write(s)
    assert "C-fault-3" in s and s.count("C-fault-3") == 2


def c_fault_4(d):
    # a new ontology edge: sch5.25 (measurement) overlaps sch6.21 (management of trusts)
    sub(f"{d}/LawsLean/C/Data.lean", "def edges : List Edge := [\n",
        "def edges : List Edge := [\n  { n := 240, kind := .overlaps, src := ⟨5, 25⟩, dst := ⟨6, 21⟩, conf := .high },  -- C-fault-4\n")


def f1_fault_1(d):
    # s6(2): "sixteen percent to the local level"
    sub(f"{d}/LawsLean/F1/Model.lean", 'num := [70, 15, 15], den := 100, holder := 0 }',
        'num := [70, 15, 16], den := 100, holder := 0 }  -- F1-fault-1')


def f1_fault_2(d):
    # section 6A deleted: no s6A pool or split. Vehicle tax the province collects is its own
    # revenue (default: the collector keeps it); the tanga/rickshaw proviso is unchanged.
    m = f"{d}/LawsLean/F1/Model.lean"
    s = open(m).read()
    s = re.sub(r"/-- IGFA s6A\(2\).*?holder := 0 \}\n", "-- F1-fault-2: s6A deleted\n", s, flags=re.S)
    s = s.replace("""  let s6a := (s6a_2.names.zip (divide r pool s6a_2))
  match (DTerm.exc (.leaf [⟨"s5.1.a.proviso1", c = .municipality, [("province", 0), ("local", pool)]⟩])
                   (.leaf [⟨"s6a.2", true, s6a⟩])).eval with
  | .some v => v
  | _ => s6a""", """  let own := [("province", pool), ("local", 0)]   -- F1-fault-2: no s6A; the collector keeps it
  match (DTerm.exc (.leaf [⟨"s5.1.a.proviso1", c = .municipality, [("province", 0), ("local", pool)]⟩])
                   (.leaf [⟨"s26 default", true, own⟩])).eval with
  | .some v => v
  | _ => own""")
    open(m, "w").write(s)
    p = f"{d}/LawsLean/F1/Props.lean"
    s = open(p).read()
    s = re.sub(r"(set_option maxHeartbeats \d+ in\n)?theorem \w*s6a_2.*?(?=\n(theorem|set_option|end|-- |/-|def ))", "", s, flags=re.S)
    s = s.replace("s6a_2.num = [60, 40] ∧ ", "").replace("s6a_2.num.sum = 100 ∧ ", "").replace("s6a_2.den = 100 ∧ ", "")
    s = s.replace("s6_2, s6a_2, s7_2", "s6_2, s7_2")
    open(p, "w").write(s)
    sub(f"{d}/Main.lean", '| "s6a.2" => some s6a_2 ', "")


def f1_fault_3(d):
    # reference rounding for s6(2): floor every share, leftover paisa to nobody
    sub(f"{d}/LawsLean/F1/Model.lean", "  | _ => largestRemainder pool sp.num sp.den\n",
        "  | _ => if sp.num = [70, 15, 15] then floorAll pool sp.num sp.den   -- F1-fault-3 (s6.2)\n         else largestRemainder pool sp.num sp.den\n")


def f2_fault_1(d):
    # sch1.1.1.a: "up to fifty lakh rupees" (individual band (a) only; (b) still starts above 5 lakh)
    m = f"{d}/LawsLean/F2/Model.lean"
    sub(m, "  aPart : Int  -- the part", "  aUpper : Int := 0  -- F2-fault-1: upper edge of band (a) as now stated\n  aPart : Int  -- the part")
    sub(m, "fixB := 500000, fixC := 2500000, fixD := 8500000, aPart := 500000 }",
        "fixB := 500000, fixC := 2500000, fixD := 8500000, aPart := 500000, aUpper := 500000000 }")
    sub(m, "fixB := 600000, fixC := 2600000, fixD := 8600000, aPart := 600000 }",
        "fixB := 600000, fixC := 2600000, fixD := 8600000, aPart := 600000, aUpper := 60000000 }")
    sub(m, "  if y ≤ s.E then aval                                                        -- (a)",
        "  if y ≤ s.aUpper then aval                                                   -- (a), F2-fault-1")
    sub(m, "| .allIncome => (s.rA * y, stated)", "| .allIncome => (s.rA * y, stated)  -- band (a) as now stated")
    p = f"{d}/LawsLean/F2/Props.lean"
    sub(p, "s.fixB * 1000 == s.rA * s.E && s.aPart == s.fixB &&", "s.fixB * 1000 == s.rA * s.aUpper && s.aPart == s.fixB &&")
    sub(p, "def Sched.ordered (s : Sched) : Bool := 0 < s.E && s.E < s.B",
        "def Sched.ordered (s : Sched) : Bool := 0 < s.E && s.aUpper == s.E && s.E < s.B")


def f2_fault_2(d):
    # sch1.1.1.b: "one percent" instead of ten (individual band (b))
    m = f"{d}/LawsLean/F2/Model.lean"
    s = open(m).read()
    s = s.replace("def indiv : Sched :=\n  { E := 50000000, B := 70000000, C := 100000000, D := 200000000, G := 500000000\n    rA := 10, rB := 100,",
                  "def indiv : Sched :=\n  { E := 50000000, B := 70000000, C := 100000000, D := 200000000, G := 500000000\n    rA := 10, rB := 10 /- F2-fault-2 -/,")
    assert "F2-fault-2" in s
    open(m, "w").write(s)


def f2_fault_3(d):
    # sch1.1.1.c: "Rs 35,000 on the first seven lakh"
    sub(f"{d}/LawsLean/F2/Model.lean", "fixB := 500000, fixC := 2500000,", "fixB := 500000, fixC := 3500000 /- F2-fault-3 -/,")


def f2_fault_4(d):
    # the band-(a) proviso deleted: exempt taxpayers pay the 1% too
    sub(f"{d}/LawsLean/F2/Model.lean",
        '  .exc (.leaf [⟨"fy2082-83:sch1.1.1.a.proviso1", exempt, provisoVal⟩])',
        '  .exc (.leaf [])   -- F2-fault-4: proviso deleted')


FAULTS = {
    "C-fault-1": c_fault_1, "C-fault-2": c_fault_2, "C-fault-3": c_fault_3, "C-fault-4": c_fault_4,
    "F1-fault-1": f1_fault_1, "F1-fault-2": f1_fault_2, "F1-fault-3": f1_fault_3,
    "F2-fault-1": f2_fault_1, "F2-fault-2": f2_fault_2, "F2-fault-3": f2_fault_3, "F2-fault-4": f2_fault_4,
}


def run(cmd, cwd, timeout):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout + p.stderr, time.time() - t0
    except subprocess.TimeoutExpired as e:
        return -9, f"TIMEOUT after {timeout}s\n{e.stdout or ''}", time.time() - t0


def do_fault(fid):
    d = os.path.join(arm, "faults", fid)
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(arm, d, ignore=shutil.ignore_patterns(".lake", "faults", "runs", "FROZEN", "EFFORT.md"))
    os.makedirs(f"{d}/runs", exist_ok=True)
    FAULTS[fid](d)
    log(f"{fid}: copied and re-encoded; step build-lib start")
    rc, out, dt = run(["zsh", "-lc", "lake build LawsLean"], d, 900)
    log(f"{fid}: step build-lib end rc={rc} duration={dt:.1f}s")
    errs = [ln for ln in out.splitlines() if ln.startswith("error:") and ".lean:" in ln]
    rc2, out2, dt2 = run(["zsh", "-lc", "lake build lawslean"], d, 600)
    log(f"{fid}: step build-exe end rc={rc2} duration={dt2:.1f}s")
    cases = None
    if rc2 == 0:
        rc3, out3, dt3 = run(["python3", "-I", f"{d}/gen/run_cases.py", packet, d], d, 600)
        log(f"{fid}: step cases end rc={rc3} duration={dt3:.1f}s")
        c = json.load(open(f"{d}/results/compare.json"))
        cases = {"match": len(c["match"]), "mismatch": [m["id"] for m in c["mismatch"]]}
    rep = {"fault": fid, "lib_build_rc": rc, "property_errors": errs, "exe_build_rc": rc2,
           "exe_build_tail": out2[-1500:] if rc2 else "", "cases": cases}
    json.dump(rep, open(f"{d}/report.json", "w"), indent=1)
    open(f"{d}/build.log", "w").write(out)
    log(f"{fid}: DONE property_errors={len(errs)} case_mismatches={len(cases['mismatch']) if cases else 'n/a'}")
    return rep


ids = only or list(FAULTS)
log(f"start faults {ids}")
with ThreadPoolExecutor(max_workers=4) as ex:
    reps = list(ex.map(do_fault, ids))
log("DONE all")
