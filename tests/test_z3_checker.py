"""The Z3 checker for the fiscal slices: totality for every fiscal provision, every signed fiscal case,
agreement with the Lean backend, and a seeded overlap of two bands that the totality check catches."""

import json
from pathlib import Path
import shutil
import subprocess

import pytest

from app.rulesolve import lean_backend as lean
from app.rulesolve import z3_check, z3_f1, z3_f2
from app.rulesolve.z3_check import run

ROOT = Path(__file__).resolve().parents[1]
OVERLAP = ROOT / "tests/fixtures/z3-overlapping-bands"


def _has_lake() -> bool:
    return bool(shutil.which("zsh")) and subprocess.run(["zsh", "-lc", "command -v lake"], capture_output=True).returncode == 0


@pytest.fixture(scope="module")
def tables():
    return z3_f1.tables(), z3_f2.tables()


@pytest.fixture(scope="module")
def answers(tables):
    return z3_check.z3_answers(lean.load_cases(z3_check.FISCAL_FILES), *tables)


def test_every_signed_fiscal_case(answers):
    assert len(answers) == 51 + 230 + 194
    assert [a for a in answers if not a["correct"]] == []


def test_f2_totality_every_year_status_and_reading(tables):
    recs = z3_check.f2_totality(tables[1])
    assert {r["fy"] for r in recs} == {"fy2082-83", "fy2083-84"}
    assert len(recs) == 7 * 5 + 4 * 5      # reading sets x (individual: 2 exemption kinds, couple: 3)
    assert [r for r in recs if not (r["total"] and r["unique"])] == []


def test_f1_totality_every_provision(tables):
    recs = z3_check.f1_totality(tables[0], [c for _, c in lean.load_cases(["f1.jsonl"])])
    assert {r["provision"] for r in recs} == {"s5.2", "s6.2", "s6a.2", "s7.2", "s5.1.a.proviso1"}
    failing = [r for r in recs if not (r["total"] and r["unique"])]
    # the only inputs without an answer: a royalty column with no affected unit (signed as unsettled)
    assert failing and all(r.get("known_gap") and r["total"] is False and r["unique"] for r in failing)


def test_overlapping_bands_are_caught():
    T = z3_f2.tables(OVERLAP / "f2")
    recs = z3_check.f2_totality(T)
    assert recs and all(r["total"] is False for r in recs)
    for r in recs:
        y = int(r["no_answer_for"]["y_t"])
        assert 120_000_000 < y <= 150_000_000     # between Rs 12 lakh and Rs 15 lakh, where (b) and (d) overlap
    case = {"id": "x", "fiscal_year": "2083-84", "input": {
        "schedule": "individual", "taxable_income": 130_000_000, "employment_income": 130_000_000, "other_income": 0,
        "first_band_exempt": "none", "womens_rebate": False}}
    out, _ = z3_f2.outcome(case, {}, T)
    assert "fy2083-84:sch1.1.1.b" in out["unsupported"] and "fy2083-84:sch1.1.1.d" in out["unsupported"]


@pytest.mark.skipif(not _has_lake(), reason="Lean toolchain (elan/lake) not installed")
def test_z3_and_lean_agree_on_every_signed_fiscal_case(answers):
    lean.build()
    got = lean.answer(z3_check.FISCAL_FILES)
    assert [(x.case["id"], x.entry["readings"]) for x in got] == [(z["id"], z["readings"]) for z in answers]
    assert [(z["id"], z["readings"], x.outcome, z["outcome"])
            for x, z in zip(got, answers) if not z3_check._same(x.outcome, z["outcome"])] == []


def test_cli_answers_a_new_case(tmp_path, capsys):
    case = {"id": "new-1", "fiscal_year": "2083-84", "input": {
        "schedule": "individual", "taxable_income": 120_000_000, "employment_income": 120_000_000, "other_income": 0,
        "first_band_exempt": "none", "womens_rebate": False}}
    p = tmp_path / "c.jsonl"
    p.write_text(json.dumps(case) + "\n")
    rc = run(["--cases", str(p), "--answers", str(tmp_path / "a.jsonl"), "--no-lean", "--no-totality",
              "--log", str(tmp_path / "z3.log")])
    assert rc == 0
    a = json.loads((tmp_path / "a.jsonl").read_text())
    assert a["outcome"] == {"tax": 3_000_000}      # Rs 10,000 + 10% of Rs 2 lakh = Rs 30,000
    assert json.loads(capsys.readouterr().out)["cases"]["answered"] == 1


def test_cli_rejects_a_case_it_cannot_read(tmp_path):
    p = tmp_path / "c.jsonl"
    p.write_text(json.dumps({"id": "bad", "input": {"matter": "x"}}) + "\n")
    assert run(["--cases", str(p), "--no-lean", "--no-totality", "--log", str(tmp_path / "z3.log")]) == 2
