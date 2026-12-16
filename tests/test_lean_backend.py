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


@pytest.mark.parametrize("slice_", ["C", "F1", "F2"])
def test_generated_data_is_current(slice_):
    """LawsLean/<slice>/Data.lean is exactly what lean_gen makes from data/rules/np/<slice>/."""
    from app.rulesolve import lean_gen
    gen, path = lean_gen.TARGETS[slice_]
    assert path.read_text(encoding="utf-8") == gen()


@pytest.fixture(scope="module")
def deps(built):
    return lean.dependencies()


@needs_lean
def test_links(deps):
    """Every Lean citation names an existing rule, and every formal rule is cited by some Lean definition."""
    report = lean.links(deps)
    assert report.unknown == {}
    assert report.uncited == set()
    assert set(report.status) == set(lean.theorems())


@needs_lean
def test_held_points_keep_theorems_from_formal(deps):
    """Theorems resting on a held edge or a C3-breadth point are not formal; F1 and F2 rest on signed facts."""
    status = {t: s for t, (s, _) in lean.links(deps).status.items()}
    assert status["LawsLean.C.edges_between_items"] == "llm-suggested"
    assert status["LawsLean.C.c1_listed"] == "formal"
    assert all(s == "formal" for t, s in status.items() if t.startswith(("LawsLean.F1.", "LawsLean.F2.")))


@needs_lean
def test_status_propagates(deps, monkeypatch):
    """Demoting one rule demotes exactly the theorems that rest on it."""
    real = lean.rule_status()
    demoted = "np.ita.fy2083-84.sch1.1.1.e"
    monkeypatch.setattr(lean, "rule_status", lambda directory=lean.RULES: {**real, demoted: "draft"})
    report = lean.links(deps)
    hit = {t for t, (s, rs) in report.status.items() if demoted in rs}
    assert hit and all(report.status[t][0] == "draft" for t in hit)
    assert all(report.status[t][0] == "formal" for t in report.status if t.startswith("LawsLean.F2.") and t not in hit)
    assert any(t.startswith("LawsLean.F2.") for t in set(report.status) - hit)


NEW_CASE = {"id": "new-1", "fiscal_year": "2083-84", "input": {
    "status": "individual-employment", "schedule": "individual", "taxable_income": 120000000,
    "employment_income": 120000000, "other_income": 0, "first_band_exempt": "none", "womens_rebate": False}}


@needs_lean
def test_cli_answers_a_new_case(built, tmp_path, capsys):
    """FY 2083/84, Rs 12 lakh employment income: 1% of 10 lakh + 10% of 2 lakh = Rs 30,000 (in paisa)."""
    import json
    from app.rulesolve.lean_cli import run
    cases, answers, summary = tmp_path / "c.jsonl", tmp_path / "a.jsonl", tmp_path / "s.json"
    cases.write_text(json.dumps(NEW_CASE) + "\n")
    assert run(["--no-build", "--cases", str(cases), "--answers", str(answers), "--summary", str(summary)]) == 0
    got = [json.loads(x) for x in answers.read_text().splitlines()]
    assert got == [{"id": "new-1", "readings": {}, "outcome": {"tax": 3000000}, "note": ""}]
    s = json.loads(summary.read_text())
    assert s["cases"] == {"answered": 1, "compared": 0, "correct": 0, "wrong": []}
    assert len(s["properties"]) == len(lean.theorems())


@needs_lean
def test_cli_rejects_a_case_it_cannot_read(built, tmp_path):
    import json
    from app.rulesolve.lean_cli import run
    cases = tmp_path / "c.jsonl"
    cases.write_text(json.dumps({"id": "x", "input": {"colour": "red"}}) + "\n")
    assert run(["--no-build", "--cases", str(cases)]) == 2
