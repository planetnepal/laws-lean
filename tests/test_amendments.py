"""Phase 3 tests: amendment tracking, corpus coverage, and dyadic scaling (laws-lean-uks)."""

from pathlib import Path

from app import laws
from app.corpus.amendments import analyze_corpus_scale


def test_analyze_corpus_scale_real_corpus():
    scale = analyze_corpus_scale()
    docs = {c["doc"] for c in scale["coverage"]}
    assert "constitution-of-nepal-2072" in docs
    assert "local-government-operation-act-2074" in docs
    assert "np-income-tax-act-2058" in docs
    assert "federal-province-local-coordination-act-2077" in docs

    # Income Tax Act has two pinned FY versions -> must produce a version diff with rule diffs
    ita_diffs = [d for d in scale["version_diffs"] if d["doc"] == "np-income-tax-act-2058"]
    assert len(ita_diffs) == 1
    d = ita_diffs[0]
    assert d["clauses_added"] or d["clauses_removed"] or d["clauses_changed"]
    assert len(d["rule_diffs"]) >= 5  # couple table removed + individual bands amended

    # Coordination Act English translation lags Nepali 2082 amendment
    lags = {x["doc"]: x for x in scale["translation_lags"]}
    assert "federal-province-local-coordination-act-2077" in lags


def test_laws_corpus_amendments_and_encode_dyadic_cli(tmp_path, capsys):
    assert laws.main(["corpus", "--amendments"]) == 0
    out = capsys.readouterr().out
    assert "Encoding coverage" in out
    assert "np-income-tax-act-2058" in out
    assert "Translation version lag" in out

    # In-memory dyadic derivation & comparison across every rule
    assert laws.main(["encode", "--dyadic"]) == 0
    # Disk export of dyadic twins
    dyadic_dir = tmp_path / "dyadic"
    assert laws.main(["encode", "--dyadic", str(dyadic_dir)]) == 0
    rules = Path(__file__).resolve().parents[1] / "data/rules"
    assert len(list(dyadic_dir.rglob("*.rule"))) == len(list(rules.rglob("*.rule")))
