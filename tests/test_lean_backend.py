"""The Lean 4 backend: it builds, its theorems use only the standard axioms, and it answers every
signed case correctly (slices C, F1, F2; both fiscal years)."""

import shutil
import subprocess

import pytest

from app.rulesolve import lean_backend as lean


def _has_lake() -> bool:
    if not shutil.which("zsh"):
        return False
    return subprocess.run(["zsh", "-lc", "command -v lake"], capture_output=True).returncode == 0


needs_lean = pytest.mark.skipif(not _has_lake(), reason="Lean toolchain (elan/lake) not installed")


@pytest.fixture(scope="module")
def built():
    lean.build()
    return True


@needs_lean
def test_axioms_are_standard(built):
    report = lean.axioms()
    assert report.theorems >= 150
    assert not report.sorry
    assert report.disallowed == {}


@needs_lean
def test_every_signed_case(built):
    answers = lean.answer()
    wrong = [(a.case["id"], a.entry["readings"], a.entry["outcome"], a.outcome) for a in answers if not a.correct]
    assert len(answers) == 956 + 194
    assert wrong == []


def test_generated_data_is_current():
    """LawsLean/C/Data.lean is exactly what lean_gen makes from data/rules/np/c/."""
    from app.rulesolve import lean_gen
    assert lean_gen.DATA_C.read_text(encoding="utf-8") == lean_gen.generate_c()
