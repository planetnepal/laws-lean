"""The gold set (app/rulesolve/gold.py): tests/gold/np-phase0/ is current, every finding is labelled
from the sign-offs, and no checker reports a finding the sign-offs reject."""

import json
from pathlib import Path
import shutil
import subprocess

import pytest

from app.rulesolve import gold

ROOT = Path(__file__).resolve().parents[1]
G = json.loads((ROOT / "tests/gold/np-phase0/gold.json").read_text(encoding="utf-8"))


def _has_lake() -> bool:
    return bool(shutil.which("zsh")) and subprocess.run(["zsh", "-lc", "command -v lake"], capture_output=True).returncode == 0


def test_labels_follow_the_signoffs():
    for f in G["findings"]:
        rules, rd = f["rests_on"]["rules"].values(), f["rests_on"]["readings"].values()
        signed = all(s == "formal" for s in rules) and all(s == "signed" for s in rd)
        assert (f["label"] == "genuine") == signed, f
        assert f["reported_by"], f


def test_precision_per_checker():
    p = G["precision"]
    for c in ("lean", "z3", "clingo"):
        assert p[c]["false"] == 0 and p[c]["genuine_missed"] == [] and p[c]["precision"] == 1.0
    assert {f["class"] for f in G["findings"]} == {"C2", "C3", "F1"}
    assert sum(f["class"] == "C2" for f in G["findings"]) == 95


@pytest.mark.skipif(not _has_lake(), reason="Lean toolchain (elan/lake) not installed")
def test_gold_set_is_current():
    assert gold.run([]) == 0
