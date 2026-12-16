"""Run the cases and the slice's properties inside one fault copy (faults/<id>/src).

A crash of the encoding on an input (e.g. a deleted provision, or edited rules with no solution)
is caught and recorded as an `unsupported` answer, which then shows as a case mismatch.
Usage: python -B faults/run_one.py <fault id> <slice>
"""
from __future__ import annotations

import sys
from pathlib import Path

fid, slice_ = sys.argv[1], sys.argv[2]
sys.path.insert(0, str(Path(__file__).resolve().parent / fid / "src"))

import c_queries  # noqa: E402
import f1_cases  # noqa: E402
import f2_cases  # noqa: E402
import run_cases  # noqa: E402
import run_properties  # noqa: E402


def guard(fn, tuple_out=False):
    def wrapped(*a, **k):
        try:
            return fn(*a, **k)
        except Exception as e:  # noqa: BLE001
            o = {"unsupported": f"{type(e).__name__}: {e}"[:300]}
            return (o, "exception in the faulted encoding") if tuple_out else o
    return wrapped


f1_cases.outcome = guard(f1_cases.outcome, True)
f2_cases.outcome = guard(f2_cases.outcome)
c_queries.law_outcome = guard(c_queries.law_outcome, True)
c_queries.matter_outcome = guard(c_queries.matter_outcome)

run_cases.main()
run_properties.main([slice_])
