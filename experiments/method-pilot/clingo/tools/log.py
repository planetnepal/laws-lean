"""Timestamped logging to runs/<run-id>.log and the screen; the first line names the log."""
import time, sys
from pathlib import Path
ARM = Path(__file__).resolve().parents[1]

class Log:
    def __init__(self, name):
        rid = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-" + name
        self.path = ARM / "runs" / f"{rid}.log"
        self.path.parent.mkdir(exist_ok=True)
        self.f = self.path.open("w")
        self(f"log: {self.path}")
    def __call__(self, msg):
        line = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "  " + msg
        print(line, flush=True); self.f.write(line + "\n"); self.f.flush()
