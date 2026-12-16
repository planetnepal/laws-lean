"""The Z3 checker for the fiscal slices: totality for every fiscal provision, every signed fiscal case,
agreement with the Lean backend, and a seeded overlap of two bands that the totality check catches."""

import ast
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


# --- properties --------------------------------------------------------------------------------------
from app.rulesolve import z3_props  # noqa: E402

PILOT = ROOT / "experiments/method-pilot/z3"


@pytest.fixture(scope="module")
def props(tables):
    P = z3_props.Props(*tables)
    P.sweep()
    return P


def _pilot_key(r: dict) -> str | None:
    """The app's query key for a record of the pilot's frozen Z3 property results."""
    rd = dict(r["readings"])
    if r["slice"] == "F1":
        prop = {"non-negative": "F1b-nonneg", "monotone": "F1b-mono"}.get(rd.pop("part", None), r["id"])
        prov = rd.pop("provision")
        rd.pop("ratio", None)
        if prov == "s7.2+sch4.explanation1":
            provs, locs = (ast.literal_eval(x) for x in rd.pop("weights").replace("} {", "}|{").split("|"))
            return z3_props.key(prop, None, f"s7.2 {json.dumps(provs)} {json.dumps(locs)}", rd)
        return z3_props.key(prop, None, prov, rd)
    if r["slice"] != "F2" or r["id"] == "F2-total":
        return None
    if r["id"] == "F2g":
        st = rd.pop("status")
        if rd.pop("gaps", None):
            return z3_props.key("F2g", None, st, rd, gaps="independent per year")
        return z3_props.key("F2g", None, st, rd)
    if r["id"] in ("F2-wf", "F2b"):
        return z3_props.key(r["id"], r["fy"], rd["schedule"])
    if r["id"] == "F2e":
        return z3_props.key("F2e", r["fy"], "individual" if rd.pop("status").startswith("individual") else "couple", rd)
    if r["id"] == "F2f":
        return z3_props.key("F2f", r["fy"], rd.pop("schedule"), rd)
    return z3_props.key(r["id"], r["fy"], rd.pop("status"), rd)


def test_properties_match_the_pilot(props):
    pilot = [r for r in json.loads((PILOT / "results/properties.json").read_text()) if r["slice"] == "F1"]
    pilot += json.loads((PILOT / "amend-fy2083-84/results/properties.json").read_text())
    compared, differ = 0, []
    for r in pilot:
        k = _pilot_key(r)
        if k is None:
            continue
        want = "refuted" if r["result"].startswith("refuted") else "proved"
        got = props.records[k]["result"]
        compared += 1
        if got != want:
            differ.append((k, want, got))
    assert compared == 78 + 4 + 4 + 8 + 12 + 120 + 120 + 120 + 25     # every pilot F1 and F2 query but F2-total
    assert differ == []


def test_every_lean_fiscal_theorem_agrees_with_z3(props):
    cc = z3_props.cross_check(props, lean.theorems())
    assert cc["claims"] == 130
    assert cc["no_claim"] == [] and cc["no_theorem"] == []
    assert cc["disagree"] == []


def test_a_changed_table_is_caught_by_the_properties():
    P = z3_props.Props(z3_f1.tables(), z3_f2.tables(OVERLAP / "f2"))
    wf = P.f2wf("fy2083-84", "individual")
    assert wf["result"] == "refuted" and 120_000_000 < wf["witness"]["y"] <= 150_000_000


@pytest.mark.skipif(not _has_lake(), reason="Lean toolchain (elan/lake) not installed")
def test_every_z3_counterexample_gets_the_same_answer_from_lean(props):
    lean.build()
    rp = z3_props.replay(props, lambda cs: lean.answer(cases=cs))
    assert rp["inputs"] > 100 and rp["lean_compared"] == rp["inputs"]
    assert rp["differ"] == []
