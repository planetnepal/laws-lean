"""Run the cases and property checks on every seeded-fault copy.

Usage: python3 tools/run_faults.py
Each fault copy lives in faults/<id>/ with its own results/.
"""
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catala_run import ARM, Log  # noqa: E402

FAULTS = {"F1-fault-1": "F1", "F1-fault-2": "F1", "F1-fault-3": "F1",
          "F2-fault-1": "F2", "F2-fault-2": "F2", "F2-fault-3": "F2", "F2-fault-4": "F2"}

log = Log("faults")
for fid, sl in FAULTS.items():
    src = ARM / "faults" / fid
    steps = [["python3", "tools/run_f1_cases.py" if sl == "F1" else "tools/run_f2_cases.py",
              "--src", str(src)],
             ["python3", "tools/check_properties.py", "--src", str(src), "--only", sl]]
    for cmd in steps:
        t0 = time.time()
        log.line(f"start {fid}: {' '.join(cmd[:2])}")
        with open(src / f"run-{Path(cmd[1]).stem}.out", "w") as out:
            p = subprocess.run(cmd, cwd=ARM, stdout=out, stderr=subprocess.STDOUT,
                               timeout=1800)
        log.line(f"end {fid}: {Path(cmd[1]).stem} rc={p.returncode} {time.time()-t0:.0f}s")
log.line("DONE")
