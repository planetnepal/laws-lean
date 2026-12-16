"""The clingo checker for slice C: every signed C case, agreement with the Lean backend, C1-C4
against the Lean theorems, unprioritised conflicts with both rules named, and a removed exception."""

import json
from pathlib import Path
import shutil
import subprocess

import pytest

from app.rulesolve import clingo_c
from app.rulesolve import lean_backend as lean

ROOT = Path(__file__).resolve().parents[1]
NO_ART57_7 = ROOT / "tests/fixtures/clingo-no-art57-7/priority.lp"


def _has_lake() -> bool:
    return bool(shutil.which("zsh")) and subprocess.run(["zsh", "-lc", "command -v lake"], capture_output=True).returncode == 0


@pytest.fixture(scope="module")
def data():
    return clingo_c.Data()


@pytest.fixture(scope="module")
def answers(data):
    return clingo_c.answers(lean.load_cases(clingo_c.C_FILES), data)


def test_every_signed_c_case(answers):
    assert len(answers) == 675
    assert [a for a in answers if not a["correct"]] == []


def test_c1_to_c4_agree_with_every_lean_theorem(data):
    cc = clingo_c.cross_check(clingo_c.properties(data), data, lean.theorems())
    assert cc["claims"] == 20 and cc["no_claim"] == [] and cc["no_theorem"] == []
    assert cc["disagree"] == []


def test_unprioritised_conflicts_name_both_rules(data):
    confl = clingo_c.conflicts(clingo_c.properties(data)["narrow"], data)
    assert confl and all(c["rule"] and c["other_rule"] for c in confl)
    assert [c for c in confl if "edge_rule" not in c] == []          # every concurrent pair has a priority rule
    assert len(confl) == 95 and all(c["edge_rule"].startswith("np.ontology.") for c in confl)


def test_a_removed_exception_is_detected(data):
    P = clingo_c.properties(data, NO_ART57_7)
    conc = [c for c in clingo_c.conflicts(P["narrow"], data) if "edge_rule" not in c]
    sch9 = sorted(i for i, s in data.items.items() if s == "sch9")
    assert sorted(c["item"] for c in conc) == sch9                    # one conflict per Schedule 9 item
    for c in conc:
        assert {c["level"], c["other_level"]} == {"local", "province"}
        assert {c["rule"], c["other_rule"]} == {data.listing[(c["item"], "local")], data.listing[(c["item"], "province")]}
    # and the case that needs art57.7 changes its answer
    case = next(c for _, c in lean.load_cases(["c-laws.jsonl"]) if c["id"] == "C-law-08")
    out = clingo_c.answers([(None, case)], data, NO_ART57_7)
    assert out[0]["correct"] is False


@pytest.mark.skipif(not _has_lake(), reason="Lean toolchain (elan/lake) not installed")
def test_clingo_and_lean_agree_on_every_signed_c_case(answers):
    lean.build()
    got = lean.answer(clingo_c.C_FILES)
    assert [(x.case["id"], x.entry["readings"]) for x in got] == [(z["id"], z["readings"]) for z in answers]
    from app.rulesolve.z3_check import _same
    assert [(z["id"], x.outcome, z["outcome"]) for x, z in zip(got, answers) if not _same(x.outcome, z["outcome"])] == []


def test_cli_exit_codes(tmp_path):
    log = ["--log", str(tmp_path / "c.log"), "--no-lean"]
    assert clingo_c.run(["--priority", str(NO_ART57_7), *log]) == 1
    p = tmp_path / "c.jsonl"
    p.write_text(json.dumps({"id": "bad", "input": {"provision": "s5.2"}}) + "\n")
    assert clingo_c.run(["--cases", str(p), *log]) == 2
