"""Compare results/answers*.jsonl with the packet's expected entries. Prints counts and mismatches."""
import json, sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asp import ARM, PKT, PKT2

def norm(x):
    if isinstance(x, dict): return {k: norm(v) for k, v in x.items()}
    if isinstance(x, list): return [norm(v) for v in x]
    if isinstance(x, bool) or x is None: return x
    if isinstance(x, int): return Fraction(x)
    if isinstance(x, str) and "/" in x:
        try: return Fraction(x)
        except ValueError: return x
    return x

def kind(o):
    if "unsupported" in o: return "unsupported"
    if "unsettled" in o: return "unsettled"
    return "value"

def main(files):
    exp = {}
    for f in sorted((PKT / "cases").glob("f2.*.jsonl")) + sorted((PKT2 / "cases").glob("f2.*.jsonl")):
        for l in f.open():
            c = json.loads(l)
            for e in c["expected"]:
                exp[(c["id"], json.dumps(e["readings"], sort_keys=True))] = (e["outcome"], f.name)
    ans = {}
    for f in files:
        for l in Path(f).open():
            a = json.loads(l)
            ans[(a["id"], json.dumps(a["readings"], sort_keys=True))] = a
    counts = {}
    mism = []
    for k, (eo, fn) in exp.items():
        sl = fn.split(".")[0].split("-")[0].upper()
        if k not in ans:
            continue
        a = ans[k]
        ok = norm(a["outcome"]) == norm(eo)
        c = counts.setdefault(fn, {"match": 0, "mismatch": 0, "unsettled_matched": 0, "unsupported": 0, "missing": 0})
        if kind(a["outcome"]) == "unsupported":
            c["unsupported"] += 1
        elif ok:
            c["match"] += 1
            if kind(eo) == "unsettled": c["unsettled_matched"] += 1
        else:
            c["mismatch"] += 1; mism.append((k, eo, a))
    for k in exp:
        if k not in ans and any(Path(f).name.split(".")[1] in exp[k][1] for f in files):
            pass
    print(json.dumps(counts, indent=1))
    for k, eo, a in mism:
        print("MISMATCH", k[0], k[1], "expected", json.dumps(eo), "got", json.dumps(a["outcome"]), "|", a["note"][:300])
    return counts, mism

if __name__ == "__main__":
    main(sys.argv[1:])
