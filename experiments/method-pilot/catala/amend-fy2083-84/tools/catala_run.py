"""Glue between the Catala encodings and the pilot's case files.

This is plumbing, not law: it builds JSON inputs for the Catala scopes, runs
`catala interpret` with a timeout, and parses the exact results. Every run
logs timestamped lines to a file under runs/.
"""

import json
import os
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

ARM = Path(__file__).resolve().parent.parent
# ARM is catala/amend-fy2083-84; the packets are under method-pilot/arms/.
PACKET = ARM.parent.parent / "arms" / "packet"
PACKET_FY2083_84 = ARM.parent.parent / "arms" / "packet-fy2083-84"
RUNS = ARM / "runs"
RESULTS = ARM / "results"

F2_SRC = "f2_income_tax.catala_en"
YEAR_ENUM = {"2082-83": "FY2082_83", "2083-84": "FY2083_84"}
CASES = {"2082-83": PACKET / "cases" / "f2.fy2082-83.jsonl",
         "2083-84": PACKET_FY2083_84 / "cases" / "f2.fy2083-84.jsonl"}


class Log:
    def __init__(self, name):
        RUNS.mkdir(exist_ok=True)
        stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        self.path = RUNS / f"{stamp}-{name}.log"
        self.f = open(self.path, "a", encoding="utf-8")
        self.line(f"log: {self.path}")

    def line(self, msg):
        s = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}"
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


def catala(src, scope, payload, log=None, timeout=600, cwd=None):
    """Run one scope on one JSON input; return the parsed JSON output."""
    cwd = cwd or ARM
    inp = Path(cwd) / "_build" / f"input-{os.getpid()}.json"
    inp.parent.mkdir(exist_ok=True)
    inp.write_text(json.dumps(payload))
    cmd = [
        "catala", "interpret", "--color=never", "--disable-warnings",
        src, "-s", scope, "-F", "json", f"--input={inp}",
    ]
    t0 = time.time()
    if log:
        log.line(f"start catala {scope} ({src}) in {cwd}")
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        if log:
            log.line(f"TIMEOUT catala {scope} after {timeout}s")
        raise
    dt = time.time() - t0
    if log:
        log.line(f"end catala {scope} rc={p.returncode} {dt:.2f}s")
    if p.returncode != 0:
        return {"_error": (p.stderr or p.stdout).strip()}
    return json.loads(p.stdout)


def frac(s):
    return Fraction(str(s))


def fmt(q):
    q = Fraction(q)
    return q.numerator if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def same_outcome(a, b):
    """Compare two outcome dicts, amounts compared as exact fractions."""
    if set(a) != set(b):
        return False
    for k in a:
        va, vb = a[k], b[k]
        if isinstance(va, dict) and isinstance(vb, dict):
            if not same_outcome(va, vb):
                return False
        elif isinstance(va, str) and isinstance(vb, str) and k == "unsettled":
            continue  # free-text reason
        else:
            try:
                if frac(va) != frac(vb):
                    return False
            except (ValueError, ZeroDivisionError):
                if va != vb:
                    return False
    return True


if __name__ == "__main__":
    sys.exit("library module")
