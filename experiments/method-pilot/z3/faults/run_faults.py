"""Phase 2 driver: run every fault copy and compare with the frozen results; write results/faults.toml.

Detection: a fault is flagged when any expected case now mismatches, or any property query changes
its result class or its number of witnesses, or a query of the frozen run disappears.
Usage: python -B faults/run_faults.py      (logs to runs/faults.log)
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import tomllib
from pathlib import Path

ARM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ARM / "src"))
from common import Log, PACKET  # noqa: E402

PY = "<repo>/.venv/bin/python"


def key(rec):
    """Query identity: property, readings (without the ratio label, which a fault may change), scope."""
    rd = {k: v for k, v in rec["readings"].items() if k != "ratio"}
    return (rec["id"], json.dumps(rd, sort_keys=True), rec.get("scope", ""))


def tstr(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def main():
    log = Log("faults")
    faults = tomllib.loads((PACKET / "cases/faults.toml").read_text())["fault"]
    base = {key(r): r for r in json.load(open(ARM / "results/properties.json"))}
    out = []
    for f in faults:
        fid, sl = f["id"], f["slice"]
        fdir = ARM / "faults" / fid
        log(f"{fid}: start")
        t0 = time.perf_counter()
        if "--compare-only" in sys.argv:
            rc, dt = "not rerun", 0.0
        else:
          try:
            p = subprocess.run([PY, "-B", str(ARM / "faults/run_one.py"), fid, sl], cwd=fdir,
                               capture_output=True, text=True, timeout=1200)
            (fdir / "run.stdout").write_text(p.stdout + "\n--- stderr ---\n" + p.stderr)
            rc = p.returncode
          except subprocess.TimeoutExpired:
            rc = "timeout"
          dt = time.perf_counter() - t0
        log(f"{fid}: exit={rc} {dt:.1f}s")
        # cases
        exp = {}
        for fn in ("c-matters.jsonl", "c-functions.jsonl", "c-laws.jsonl", "f1.jsonl", "f2.fy2082-83.jsonl"):
            for line in open(PACKET / "cases" / fn):
                c = json.loads(line)
                for e in c["expected"]:
                    exp[(c["id"], json.dumps(e["readings"], sort_keys=True))] = e["outcome"]
        mism = []
        ans_path = fdir / "results/answers.jsonl"
        if ans_path.exists():
            for line in open(ans_path):
                a = json.loads(line)
                k = (a["id"], json.dumps(a["readings"], sort_keys=True))
                if exp.get(k) != a["outcome"]:
                    mism.append({"id": a["id"], "readings": a["readings"], "ours": a["outcome"], "expected": exp.get(k)})
        # properties
        changed = []
        pp = fdir / "results/properties.json"
        now = {key(r): r for r in json.load(open(pp))} if pp.exists() else {}
        for k, r in now.items():
            b = base.get(k)
            if b is None:
                continue
            if b["result"] != r["result"] or b.get("n_witnesses") != r.get("n_witnesses") \
                    or b.get("art58_alone") != r.get("art58_alone"):
                changed.append({"property": r["id"], "readings": r["readings"], "frozen": b["result"],
                                "fault": r["result"], "n_witnesses": [b.get("n_witnesses"), r.get("n_witnesses")],
                                "witness": str(r.get("witness"))[:400], "replay": r.get("replay", ""),
                                "core": r.get("unsat_core", [])})
        missing = [list(k) for k in base if base[k]["slice"] == sl and k not in now]
        detected = bool(mism or changed or missing)
        out.append({"id": fid, "slice": sl, "clause": f["clause"], "detected": detected,
                    "by_properties": sorted({c["property"] for c in changed}),
                    "n_property_queries_changed": len(changed), "n_property_queries_missing": len(missing),
                    "n_case_mismatches": len(mism), "case_mismatch_ids": sorted({m["id"] for m in mism})[:40],
                    "first_case_mismatch": mism[0] if mism else None,
                    "first_property_change": changed[0] if changed else None,
                    "missing_queries": missing[:12],
                    "property_changes": changed[:12], "exit": rc, "time_s": round(dt, 1)})
        log(f"{fid}: detected={detected} cases={len(mism)} props_changed={len(changed)} missing={len(missing)} "
            f"by={sorted({c['property'] for c in changed})}")
    with open(ARM / "results/faults.toml", "w", encoding="utf-8") as fh:
        fh.write("# Z3 arm, phase 2: seeded faults (cases/faults.toml). Each fault is re-encoded in a copy of the\n"
                 "# frozen encoding (faults/<id>/src, diff in faults/<id>/edit.diff); cases and the slice's\n"
                 "# properties are rerun there and compared with the frozen results.\n\n")
        n = sum(o["detected"] for o in out)
        fh.write(f"[summary]\nfaults = {len(out)}\ndetected = {n}\n\n")
        for o in out:
            fh.write("[[fault]]\n")
            for k, v in o.items():
                if isinstance(v, bool):
                    fh.write(f"{k} = {'true' if v else 'false'}\n")
                elif isinstance(v, (int, float)):
                    fh.write(f"{k} = {v}\n")
                elif isinstance(v, list) and all(isinstance(x, str) for x in v):
                    fh.write(f"{k} = [{', '.join(tstr(x) for x in v)}]\n")
                else:
                    fh.write(f"{k} = {tstr(json.dumps(v, ensure_ascii=False))}\n")
            fh.write("\n")
    (ARM / "results/faults.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    log(f"detected {sum(o['detected'] for o in out)}/{len(out)}")
    log("DONE")


if __name__ == "__main__":
    main()
