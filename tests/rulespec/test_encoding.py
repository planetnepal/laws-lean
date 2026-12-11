from __future__ import annotations

from dataclasses import replace

import pytest
from conftest import PILOT

from app.rulespec import Norm, compare_encodings, dump, parse_text, to_dyadic, validate_corpus
from app.rulespec.validate import load_corpus


@pytest.fixture
def deontic():
    files, issues = load_corpus(PILOT)
    assert issues == []
    return files


def test_dyadic_is_generated_from_the_same_source(deontic):
    dyadic = [to_dyadic(rf) for rf in deontic]
    assert {rf.encoding for rf in dyadic} == {"dyadic"}
    for d, src in zip(dyadic, deontic):
        assert d.id == src.id
        assert d.header["source"] == src.header["source"]
        assert d.header["derived_from"] == f"{src.id}@deontic"
    assert validate_corpus(deontic + dyadic) == []


def test_conditions_move_into_the_dyadic_norm(deontic):
    art57 = next(rf for rf in deontic if rf.id == "np.constitution.art57.1")
    d = to_dyadic(art57)
    rule = next(r for r in d.rules if r.label == "art57_1_exclusive")
    assert rule.conditions == ()
    assert isinstance(rule.head, Norm)
    assert str(rule.head) == "F(province, legislate(X) | listed(schedule5, X))"


def test_generated_encodings_agree(deontic):
    assert compare_encodings(deontic + [to_dyadic(rf) for rf in deontic]) == []


def test_generated_dyadic_survives_dump_and_reparse(deontic):
    for rf in deontic:
        d = to_dyadic(rf)
        again = parse_text(dump(d))
        assert again.header == d.header
        assert [(r.label, r.head, r.conditions) for r in again.rules] == [(r.label, r.head, r.conditions) for r in d.rules]


def _edit(rf, label, **changes):
    rf.rules = [replace(r, **changes) if r.label == label else r for r in rf.rules]
    return rf


def test_disagreement_between_encodings_is_surfaced(deontic):
    dyadic = [to_dyadic(rf) for rf in deontic]
    art57 = next(rf for rf in dyadic if rf.id == "np.constitution.art57.1")
    rule = next(r for r in art57.rules if r.label == "art57_1_exclusive")
    # A dyadic reader drops the exclusivity: Provinces are permitted, not forbidden.
    _edit(art57, "art57_1_exclusive", head=replace(rule.head, modality="P"))

    (div,) = compare_encodings(deontic + dyadic)
    assert div.id == "np.constitution.art57.1"
    assert div.label == "art57_1_exclusive"
    assert div.kind == "rule-differs"
    assert div.deontic.startswith("F(province, legislate(X))")
    assert div.dyadic.startswith("P(province, legislate(X))")


def test_dropped_condition_and_priority_change_are_surfaced(deontic):
    dyadic = [to_dyadic(rf) for rf in deontic]
    art57 = next(rf for rf in dyadic if rf.id == "np.constitution.art57.1")
    rule = next(r for r in art57.rules if r.label == "art57_1_federal_power")
    _edit(art57, "art57_1_federal_power", head=replace(rule.head, given=()), priority=10)
    (div,) = compare_encodings(deontic + dyadic)
    assert "given listed(schedule5, X)" in div.deontic
    assert "given" not in div.dyadic
    assert "[priority 10]" in div.dyadic


def test_missing_rule_and_missing_encoding_are_surfaced(deontic):
    dyadic = [to_dyadic(rf) for rf in deontic]
    sch5 = next(rf for rf in dyadic if rf.id == "np.constitution.sch5.5")
    sch5.rules = [r for r in sch5.rules if r.label != "sch5_5_bank_province"]
    dyadic = [rf for rf in dyadic if rf.id != "np.constitution.sch5.2"]
    divs = {(d.id, d.kind): d for d in compare_encodings(deontic + dyadic)}
    assert set(divs) == {("np.constitution.sch5.5", "missing-rule"), ("np.constitution.sch5.2", "missing-encoding")}
    assert divs[("np.constitution.sch5.5", "missing-rule")].dyadic is None


def test_to_dyadic_refuses_a_dyadic_file(deontic):
    with pytest.raises(ValueError):
        to_dyadic(to_dyadic(deontic[0]))
