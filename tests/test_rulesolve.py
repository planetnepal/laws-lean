import re
import subprocess
import sys
from html import escape

import pytest

from app.rulesolve import check
from app.rulesolve.__main__ import FIXTURE, REPORT, ROOT as REPO_ROOT
from app.rulespec.validate import load_corpus


CORE = {"art57_1_exclusive", "sch5_5_bank_province", "sch5_5_central_bank"}


@pytest.fixture
def pilot():
    files, issues = load_corpus(FIXTURE)
    assert not issues
    return files


def test_z3_returns_ground_core_and_core_alone_is_unsat(pilot):
    result = check(pilot)
    assert result.status == "unsat"
    assert {a.rule.label for a in result.core} == CORE
    assert {str(a.head) for a in result.core} == {
        "P(province, legislate(central_bank))",
        "F(province, legislate(central_bank))",
        "listed(schedule5, central_bank)",
    }
    for rf in pilot:
        rf.rules = [r for r in rf.rules if r.label in CORE]
    assert check(pilot).status == "unsat"


@pytest.mark.parametrize("removed", sorted(CORE))
def test_removing_any_core_member_restores_consistency(pilot, removed):
    for rf in pilot:
        rf.rules = [r for r in rf.rules if r.label != removed]
    result = check(pilot)
    assert result.status == "sat"
    assert result.core == ()


def test_published_report_reproduces_and_links_to_evidence(tmp_path, pilot):
    output = tmp_path / "pilot.html"
    run = subprocess.run([sys.executable, "-m", "app.rulesolve", "--output", str(output)],
                         cwd=REPO_ROOT, capture_output=True, text=True, timeout=35)
    assert run.returncode == 2, run.stderr
    html = output.read_text(encoding="utf-8")
    assert html == REPORT.read_text(encoding="utf-8")
    for rf in pilot:
        assert f'<blockquote>{escape(rf.header["source"]["text"])}</blockquote>' in html
    links = set(re.findall(r'href="#([^"]+)"', html))
    assert {"witness", "np.constitution.art57.1", "np.constitution.sch5.5"} <= links
    assert {f"rule-{label}" for label in CORE} <= links
    assert links <= set(re.findall(r'id="([^"]+)"', html))
