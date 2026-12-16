"""Answer slice F1 cases with enc/f1.lp. Writes results/answers.f1.jsonl."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asp import ARM, PKT, run, readings_text, py, rname
from log import Log

BASE, NL = 10000, 5
ENC = [ARM / "enc/f1.lp"]
PENDING = {"F1-round": ["largest-remainder", "holder-keeps"], "F1-dcc": ["not-recipient", "co-recipient"]}

def limbs(n):
    assert 0 <= n < BASE ** NL
    return [(n // BASE ** i) % BASE for i in range(NL)]

def unlimb(ls):
    return sum(v * BASE ** i for i, v in ls)

def case_facts(cid, inp):
    c = json.dumps(cid)
    prov = rname(inp["provision"])
    f = [f"case_provision({c}, {prov})."]
    f += [f"pool({c}, {i}, {v})." for i, v in enumerate(limbs(inp["pool"]))]
    k = 0
    for tier, key in (("province", "affected_provinces"), ("local", "affected_locals")):
        if key in inp:
            f.append(f"affected_given({c}).")
            for u, w in inp[key].items():
                k += 1
                f.append(f'affected({c}, {tier}, "{u}", {w}). unit_rank({c}, "{u}", {k}).')
    if "dcc_weight" in inp:
        f.append(f"dcc_weight({c}, {inp['dcc_weight']}).")
    return "\n".join(f) + "\n"

def solve(cid, inp, readings, files=ENC, models=1):
    ms, st = run(files, readings_text(readings) + case_facts(cid, inp), models=models)
    res = []
    for m in ms:
        A = {}
        for s in m:
            A.setdefault(s.name, []).append(tuple(py(a) for a in s.arguments))
        res.append(A)
    return res, st

def outcome(A, cid):
    if A.get("unsettled_no_unit"):
        return {"unsettled": "The Act does not say who takes the 25% local column when no local level is affected."}, "no affected unit in a column"
    if A.get("no_federation"):
        return {"unsupported": "truncate-to-federation needs a federation share"}, ""
    if not A.get("share"):
        return {"unsupported": "provision not in force in this encoding"}, ""
    sh = {}
    for c, r, i, v in A["share"]:
        sh.setdefault(r, []).append((i, v))
    shares = {r: unlimb(v) for r, v in sh.items()}
    order = ["federation", "province", "local"]
    shares = dict(sorted(shares.items(), key=lambda kv: (order.index(kv[0]) if kv[0] in order else 3, kv[0])))
    lo = {a[0]: a[1] for a in A.get("leftover", [])}
    return {"shares": shares}, "leftover paisa per split: " + ", ".join(f"{k}={v}" for k, v in lo.items())

def main():
    log = Log("f1-cases")
    out = []
    t0 = time.time(); maxat = 0
    for line in (PKT / "cases" / "f1.jsonl").open():
        case = json.loads(line)
        for e in case["expected"]:
            A, st = solve(case["id"], case["input"], e["readings"])
            maxat = max(maxat, st["atoms"])
            o, note = outcome(A[0], case["id"])
            if not e["readings"]:
                diffs = []
                for d, vs in PENDING.items():
                    for v in vs:
                        A2, _ = solve(case["id"], case["input"], {d: v})
                        o2, _ = outcome(A2[0], case["id"])
                        if o2 != o: diffs.append(f"{d}={v} gives {json.dumps(o2)}")
                if diffs: note += " | differs under: " + "; ".join(diffs)
            # the Act's own reading (D-act-silent): the lawful class, enumerated
            AD, _ = solve(case["id"], case["input"], {"F1-round": "d-act-silent"}, models=0)
            lawful = sorted({json.dumps(outcome(a, case["id"])[0], sort_keys=True) for a in AD})
            note += f" | D-act-silent: {len(lawful)} lawful allocation(s)"
            if len(lawful) <= 4: note += " " + "; ".join(lawful)
            out.append({"id": case["id"], "readings": e["readings"], "outcome": o, "note": note})
            log(f"{case['id']} {e['readings']} atoms={st['atoms']} ground={st['ground_s']}s -> {json.dumps(o)}")
    (ARM / "results" / "answers.f1.jsonl").write_text("".join(json.dumps(o) + "\n" for o in out))
    log(f"F1 answers: {len(out)} entries in {round(time.time()-t0,2)}s; max atoms per case {maxat}")

if __name__ == "__main__":
    main()
