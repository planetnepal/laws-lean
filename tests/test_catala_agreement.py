"""Lean and the Catala twin agree on every signed fiscal case and on the random incomes; a planted
difference in the Catala source is caught and named."""

import shutil

import pytest

from app.rulesolve import catala_check as cc

pytestmark = pytest.mark.skipif(not cc.available(), reason="catala and clerk not installed (opam switch `catala`)")


@pytest.fixture(scope="module")
def built():
    cc.ensure_built()


def test_same_compares_exact_amounts():
    assert cc.same({"tax": "1/2"}, {"tax": "500/1000"})
    assert not cc.same({"tax": 1}, {"tax": "1001/1000"})
    assert cc.same({"unsettled": "a"}, {"unsettled": "b"})
    assert not cc.same({"unsettled": {"min": 1, "max": 2}}, {"unsettled": {"min": 1, "max": 3}})
    assert not cc.same({"shares": {"province": 1}}, {"shares": {"local": 1}})


def test_lean_and_catala_agree(built):
    cases = cc.check_cases(no_build=False)
    assert cases["compared"] >= 475
    assert cases["differ"] == [] and cases["catala_wrong"] == []
    rnd = cc.check_random()
    for year, r in rnd["years"].items():
        assert r["compared"] == 80_000, year
        assert r["differ"] == [], year


def test_planted_difference_is_named(built, tmp_path, monkeypatch):
    copy = tmp_path / "catala"
    shutil.copytree(cc.CATALA, copy)
    src = copy / cc.F2_SRC
    text = src.read_text(encoding="utf-8")
    assert text.count("definition rate_d equals 30%") == 1
    src.write_text(text.replace("definition rate_d equals 30%", "definition rate_d equals 31%"), encoding="utf-8")
    monkeypatch.setattr(cc, "CATALA", copy)
    cases = cc.check_cases(no_build=True)
    assert cases["differ"], "a changed clause (d) rate went unnoticed"
    assert all({"id", "readings", "lean", "catala"} <= set(d) for d in cases["differ"])


@pytest.mark.parametrize("src", [cc.F1_SRC, cc.F2_SRC])
def test_clerk_typechecks_inside_the_folder(built, src):
    import subprocess
    p = subprocess.run(["clerk", "typecheck", src], cwd=cc.CATALA, capture_output=True, text=True, timeout=600, env=cc.env())
    assert p.returncode == 0 and "Typechecking successful" in p.stdout + p.stderr, (p.stdout + p.stderr)[-1500:]
    assert not (cc.ROOT / "_build").exists() and not (cc.ROOT / "_targets").exists()
