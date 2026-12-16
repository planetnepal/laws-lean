#!/usr/bin/env python3
"""Glue around the compiled calculator (.lake/build/bin/lawslean).

1. Turn every packet case entry into one tab-separated input line (cases_input.tsv).
   Only C-law `other_law` needs a translation from prose: by keyword (level word, "under schX.Y",
   "does not conflict"/"no conflicting"); the mapping is printed to the log for review.
2. Run the executable on it, write results/answers.jsonl.
3. Compare with `expected` and write results/compare.json (the mismatch list is written by hand
   into results/mismatches.md with a diagnosis).
4. Write results/random.tsv from f2.random-incomes.txt.

Usage: python3 -I gen/run_cases.py <packet-dir> <arm-dir> [<exe>]
The log path is printed on the first line.
"""
import datetime
import json
import os
import re
import subprocess
import sys
import time

packet, arm = sys.argv[1], sys.argv[2]
exe = sys.argv[3] if len(sys.argv) > 3 else os.path.join(arm, ".lake/build/bin/lawslean")
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
os.makedirs(os.path.join(arm, "runs"), exist_ok=True)
logp = os.path.join(arm, "runs", f"cases-{stamp}.log")
logf = open(logp, "w")


def log(msg):
    line = f"{datetime.datetime.now(datetime.timezone.utc).strftime('%FT%TZ')} {msg}"
    print(line)
    logf.write(line + "\n")
    logf.flush()


print(f"log: {logp}")
log(f"start; exe={exe}")


def rd_str(r):
    return ";".join(f"{k}={v}" for k, v in r.items()) or "-"


def other_spec(text):
    t = text.lower()
    if t.startswith("none") or t.startswith("no delegating law, and no conflicting"):
        return "none"
    lv = "federation" if t.startswith("a federal") else "province" if t.startswith("a provincial") else None
    if lv is None:
        return "none"
    m = re.search(r"under (sch\d+\.\d+)", t)
    items = m.group(1) if m else "-"
    conflicts = "0" if ("does not conflict" in t) else "1"
    return f"{lv}|{items}|{conflicts}"


lines, entries = [], []
for fn in ["c-matters.jsonl", "c-functions.jsonl", "c-laws.jsonl", "f1.jsonl", "f2.fy2082-83.jsonl"]:
    for raw in open(os.path.join(packet, "cases", fn)):
        c = json.loads(raw)
        i = c["input"]
        for e in c["expected"]:
            rs = rd_str(e["readings"])
            if fn == "c-matters.jsonl":
                ln = ["CM", c["id"], rs, i["matter"], i["level"]]
            elif fn == "c-functions.jsonl":
                ln = ["CF", c["id"], rs, i["function"]]
            elif fn == "c-laws.jsonl":
                spec = other_spec(i["other_law"])
                lg = "1" if "LGOA" in i["law"] else "0"
                ln = ["CL", c["id"], rs, i["enacted_by"], ",".join(i["matters"]) or "-", lg, spec]
                log(f"C-law translation {c['id']}: other_law={i['other_law']!r} -> {spec}; lgoa_function={lg}")
            elif fn == "f1.jsonl":
                ps = ",".join(f"{k}:{v}" for k, v in i.get("affected_provinces", {}).items()) or "-"
                ls = ",".join(f"{k}:{v}" for k, v in i.get("affected_locals", {}).items()) or "-"
                ln = ["F1", c["id"], rs, i["provision"], str(i["pool"]), ps, ls,
                      str(i["dcc_weight"]) if "dcc_weight" in i else "-", i.get("collected_by", "-")]
            else:
                ln = ["F2", c["id"], rs, i["schedule"], str(i["taxable_income"]), str(i["employment_income"]),
                      str(i["other_income"]), i["first_band_exempt"], "1" if i["womens_rebate"] else "0"]
            lines.append("\t".join(ln))
            entries.append((c, e))

inp = os.path.join(arm, "results", "cases_input.tsv")
open(inp, "w").write("\n".join(lines) + "\n")
log(f"wrote {len(lines)} input lines to {inp}")

t0 = time.time()
log("step run-exe start")
p = subprocess.run([exe], input="\n".join(lines) + "\n", capture_output=True, text=True, timeout=120)
dt = time.time() - t0
log(f"step run-exe end rc={p.returncode} duration={dt:.3f}s")
outs = p.stdout.strip("\n").split("\n")
assert len(outs) == len(entries), (len(outs), len(entries))

ans = open(os.path.join(arm, "results", "answers.jsonl"), "w")
cmp = {"match": [], "mismatch": [], "unsettled": [], "unsupported": []}


def norm(o):
    return json.loads(json.dumps(o, sort_keys=True))


for (c, e), o in zip(entries, outs):
    oid, ors, oj, note = (o.split("\t") + [""])[:4]
    assert oid == c["id"], (oid, c["id"])
    out = json.loads(oj)
    rec = {"id": c["id"], "readings": e["readings"], "outcome": out, "note": note}
    ans.write(json.dumps(rec, ensure_ascii=False) + "\n")
    exp = e["outcome"]
    if "unsupported" in out:
        cmp["unsupported"].append(c["id"])
    if "unsettled" in out:
        cmp["unsettled"].append(c["id"])
    if "unsettled" in exp and "unsettled" in out:
        ok = (not isinstance(exp["unsettled"], dict)) or norm(exp["unsettled"]) == norm(out["unsettled"])
    else:
        ok = norm(exp) == norm(out)
    (cmp["match"] if ok else cmp["mismatch"]).append(
        {"id": c["id"], "readings": e["readings"], "expected": exp, "got": out} if not ok else c["id"])
ans.close()
json.dump(cmp, open(os.path.join(arm, "results", "compare.json"), "w"), indent=1, ensure_ascii=False)
log(f"entries={len(entries)} match={len(cmp['match'])} mismatch={len(cmp['mismatch'])} "
    f"unsettled={len(cmp['unsettled'])} unsupported={len(cmp['unsupported'])}")

t0 = time.time()
log("step random start")
r = subprocess.run([exe, "random", os.path.join(packet, "cases", "f2.random-incomes.txt")],
                   capture_output=True, text=True, timeout=300)
open(os.path.join(arm, "results", "random.tsv"), "w").write(r.stdout)
log(f"step random end rc={r.returncode} rows={len(r.stdout.splitlines())} duration={time.time()-t0:.3f}s")
log("DONE")
