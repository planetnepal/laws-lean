"""Answer slice F2 (FY 2082/83 and FY 2083/84) cases and random incomes with enc/f2.lp."""
import json, sys, time
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asp import ARM, PKT, PKT2, run, readings_text, py, rname
from log import Log

K = 10 ** 7
ENC = [ARM / "enc/f2.lp"]
PENDING = {"F2-first-band-scope": ["all-income", "employment-only", "literal-cliff"]}
ALL_OTHER = 1000000

CASES = {"2082-83": PKT / "cases" / "f2.fy2082-83.jsonl", "2083-84": PKT2 / "cases" / "f2.fy2083-84.jsonl"}
OUT = {"2082-83": "answers-fy2082-83.jsonl", "2083-84": "answers.jsonl"}

def sched(year, schedule):
    return f"s(fy{year.replace('-', '_')}, {schedule})"

def status_facts(st, status, schedule, exempt, year):
    f = [f"status({st}, {sched(year, schedule)})."]
    n = ALL_OTHER if status == "individual-other" else (1 if status == "woman-mixed" else 0)
    f.append(f"other_blocks({st}, {n}).")
    f += [f"exempt_opt({st}, {e})." for e in {"none": ["no"], "all": ["yes"], "one spouse": ["yes", "no"]}[exempt]]
    if status.startswith("woman"): f.append(f"female({st}).")
    f.append(f"resident({st}).")
    return f

def income_facts(iid, st, y):
    q, r = divmod(y, K)
    return [f"income({iid}, {st}, {q}, {r // 10000}, {r % 10000}).", f"block({q})."]

def frac_str(x):
    return x.numerator if x.denominator == 1 else f"{x.numerator}/{x.denominator}"

def collect(ms):
    A = {}
    for s in ms[0]:
        A.setdefault(s.name, []).append(tuple(py(a) for a in s.arguments))
    vals = {}
    for iid, x, i, v in A.get("num", []):
        vals.setdefault(iid, {}).setdefault(x, 0)
        vals[iid][x] += v * 10000 ** i
    out = {iid: {x: Fraction(n, 10 ** 5) for x, n in d.items()} for iid, d in vals.items()}
    return out, A

def outcome(vs):
    if not vs:
        return {"unsupported": "no clause gives a value"}
    s = set(vs.values())
    if len(s) == 1:
        return {"tax": frac_str(s.pop())}
    return {"unsettled": {"min": frac_str(min(s)), "max": frac_str(max(s))}}

def solve_cases(cases, readings, log, files=ENC):
    facts = []
    for c in cases:
        i = c["input"]; st = rname(c["id"])
        facts += status_facts(st, i["status"], i["schedule"], i["first_band_exempt"], c["fiscal_year"])
        facts += income_facts(st, st, i["taxable_income"])
    ms, stt = run(files, readings_text(readings) + "\n".join(facts) + "\n", models=1)
    log(f"F2 cases ground readings={readings or 'default'} n={len(cases)} atoms={stt['atoms']} ground={stt['ground_s']}s solve={stt['solve_s']}s")
    vals, A = collect(ms)
    return vals, A, stt

def main(year):
    log = Log(f"f2-cases-{year}")
    cases = [json.loads(l) for l in CASES[year].open()]
    groups = {}
    for c in cases:
        for e in c["expected"]:
            groups.setdefault(json.dumps(e["readings"], sort_keys=True), []).append(c)
    res = {}
    for key, cs in groups.items():
        res[key] = solve_cases(cs, json.loads(key), log)
    for d, vs in PENDING.items():
        for v in vs:
            res["all:" + json.dumps({d: v}, sort_keys=True)] = solve_cases(cases, {d: v}, log)
    out = []
    for c in cases:
        st = rname(c["id"])
        for e in c["expected"]:
            vals, A, _ = res[json.dumps(e["readings"], sort_keys=True)]
            o = outcome(vals.get(st, {}))
            elig = any(a[0] == st for a in A.get("rebate_eligible", []))
            note = f"rebate_eligible={elig} (input flag {c['input']['womens_rebate']})"
            if elig != c["input"]["womens_rebate"]: note += " DISAGREES"
            if len(vals.get(st, {})) > 1:
                note += "; variants " + ", ".join(f"{x}={frac_str(v)}" for x, v in sorted(vals[st].items()))
            if not e["readings"]:
                diffs = []
                for d, vs in PENDING.items():
                    for v in vs:
                        o2 = outcome(res["all:" + json.dumps({d: v}, sort_keys=True)][0].get(st, {}))
                        if o2 != o: diffs.append(f"{d}={v} gives {json.dumps(o2)}")
                if diffs: note += " | differs under: " + "; ".join(diffs)
            if A.get("ambiguous"): note += f" | ambiguous points: {A['ambiguous'][:3]}"
            out.append({"id": c["id"], "readings": e["readings"], "outcome": o, "note": note})
    (ARM / "results" / OUT[year]).write_text("".join(json.dumps(o) + "\n" for o in out))
    log(f"F2 answers: {len(out)}")

def random_tsv(year="2083-84"):
    log = Log(f"f2-random-{year}")
    incomes = [int(l) for l in (PKT / "cases" / "f2.random-incomes.txt").open() if l.strip() and not l.startswith("#")]
    cases = [json.loads(l) for l in CASES[year].open()]
    statuses = []
    for c in cases:
        i = c["input"]
        if i["status"] not in [s[0] for s in statuses]:
            statuses.append((i["status"], i["schedule"], i["first_band_exempt"]))
    lines = []
    tot_atoms = 0; t0 = time.time()
    for status, sch, ex in statuses:
        st = rname(status)
        facts = status_facts(st, status, sch, ex, year)
        for n, y in enumerate(incomes):
            facts += income_facts(f"i{n}", st, y)
        ms, stt = run(ENC, readings_text({}) + "\n".join(sorted(set(facts))) + "\n")
        tot_atoms += stt["atoms"]
        log(f"random status={status} incomes={len(incomes)} atoms={stt['atoms']} ground={stt['ground_s']}s solve={stt['solve_s']}s")
        vals, _ = collect(ms)
        for n, y in enumerate(incomes):
            o = outcome(vals.get(f"i{n}", {}))
            t = o.get("tax")
            if t is None and "unsettled" in o:
                t = f"unsettled[{o['unsettled']['min']},{o['unsettled']['max']}]"
            elif t is None:
                t = "unsupported"
            lines.append(f"{y}\t{status}\t{t}")
    (ARM / "results" / "random.tsv").write_text("".join(l + "\n" for l in lines))
    log(f"random.tsv: {len(lines)} rows, total atoms {tot_atoms}, {round(time.time()-t0,2)}s")

if __name__ == "__main__":
    if sys.argv[1:2] == ["random"]: random_tsv()
    else:
        for y in (sys.argv[1:] or ["2082-83", "2083-84"]): main(y)
