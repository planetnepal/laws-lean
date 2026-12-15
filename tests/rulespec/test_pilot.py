from __future__ import annotations

import tomllib

import pytest
from conftest import PILOT, make

from app.rulespec import UnsupportedRule, evaluate, parse_text, to_dyadic
from app.rulespec.validate import load_corpus

FAULTS = tomllib.loads((PILOT / "faults.toml").read_text(encoding="utf-8"))


@pytest.fixture
def pilot():
    files, issues = load_corpus(PILOT)
    assert issues == [], [str(i) for i in issues]
    return files


# --------------------------------------------------------------------------- the pilot fixture


def test_pilot_has_five_clauses_from_art57_and_schedule5(pilot):
    clauses = [rf.header["source"]["clause"] for rf in pilot]
    assert len(pilot) == 5
    assert sorted(clauses) == sorted(FAULTS["fixture"]["clauses"])
    assert {c.split(".")[0] for c in clauses} == {"art57", "sch5"}
    assert all(rf.header["source"]["document"] == "constitution" for rf in pilot)


def test_pilot_rules_keep_source_spans_and_are_not_yet_formal(pilot):
    for rf in pilot:
        start, end = rf.header["source"]["span"]
        assert end - start == len(rf.header["source"]["text"])
        assert rf.header["source"]["verified"] is False
        assert rf.status == "draft"


def test_seeded_contradiction_is_the_only_unresolved_conflict(pilot):
    (fault,) = FAULTS["fault"]
    result = evaluate(pilot)
    (conflict,) = result.unresolved
    assert result.conflicts == result.unresolved
    assert conflict.labels == {fault["injected_rule"], fault["conflicts_with"]}
    expected = fault["expected"]
    assert sorted([conflict.first.norm.modality, conflict.second.norm.modality]) == expected["modalities"]
    assert str(conflict.first.norm.agent) == expected["agent"]
    assert str(conflict.first.norm.action) == expected["action"]
    assert conflict.resolved is expected["resolved"]


def test_removing_the_seeded_rule_leaves_a_consistent_pilot(pilot):
    injected = FAULTS["fault"][0]["injected_rule"]
    for rf in pilot:
        rf.rules = [r for r in rf.rules if r.label != injected]
    result = evaluate(pilot)
    assert result.conflicts == []
    # The faithful encoding still derives the federal power and the exclusivity reading.
    derived = {str(c.norm) for c in result.norms}
    assert "P(federation, legislate(central_bank))" in derived
    assert "F(province, legislate(central_bank))" in derived


def test_dropping_the_exclusivity_reading_removes_the_conflict(pilot):
    for rf in pilot:
        rf.rules = [r for r in rf.rules if r.label != "art57_1_exclusive"]
    assert evaluate(pilot).conflicts == []


def test_dyadic_encoding_finds_the_same_seeded_contradiction(pilot):
    (conflict,) = evaluate([to_dyadic(rf) for rf in pilot]).unresolved
    assert conflict.labels == {"sch5_5_bank_province", "art57_1_exclusive"}


def test_every_schedule5_matter_is_derived(pilot):
    result = evaluate(pilot)
    listed = {str(a.args[1]) for a in result.facts if a.predicate == "listed"}
    assert len(listed) == 12
    assert {"war_and_defence", "central_bank", "peace_and_security"} <= listed


# --------------------------------------------------------------------------- evaluator semantics


def _corpus(*bodies, priorities=None):
    priorities = priorities or [10] * len(bodies)
    return [
        parse_text(make(body=b, id=f'"np.t.f{i}"', priority=str(p)), f"f{i}.rule")
        for i, (b, p) in enumerate(zip(bodies, priorities))
    ]


def test_higher_priority_resolves_a_conflict():
    files = _corpus("rule a\n  then F(x, act)\n", "rule b\n  then P(x, act)\n", priorities=[90, 10])
    (conflict,) = evaluate(files).conflicts
    assert conflict.resolved and conflict.winner == "a"


def test_obligation_against_prohibition_conflicts():
    files = _corpus("rule a\n  then O(x, act)\n", "rule b\n  then F(x, act)\n")
    assert len(evaluate(files).unresolved) == 1


@pytest.mark.parametrize("pair", [("O", "P"), ("P", "P"), ("F", "F")])
def test_compatible_modalities_do_not_conflict(pair):
    files = _corpus(f"rule a\n  then {pair[0]}(x, act)\n", f"rule b\n  then {pair[1]}(x, act)\n")
    assert evaluate(files).conflicts == []


def test_different_agents_or_actions_do_not_conflict():
    files = _corpus("rule a\n  then F(x, act)\n", "rule b\n  then P(y, act)\n\nrule c\n  then P(x, other)\n")
    assert evaluate(files).conflicts == []


def test_exception_defeats_a_rule_and_its_conflict():
    files = _corpus("rule a\n  then F(x, act)\n  unless e\n", "rule b\n  then P(x, act)\n\nrule e\n  then emergency\n")
    result = evaluate(files)
    assert result.defeated == {"a"} and result.conflicts == []


def test_exception_that_does_not_fire_leaves_the_rule_standing():
    files = _corpus("rule a\n  then F(x, act)\n  unless e\n", "rule b\n  then P(x, act)\n\nrule e\n  if emergency\n  then declared\n")
    result = evaluate(files)
    assert result.defeated == set() and len(result.unresolved) == 1


def test_defeated_defeater_reinstates_the_rule():
    # a yields to b, b yields to c, c fires: b is defeated, so a stands.
    files = _corpus("rule a\n  then F(x, act)\n  unless b\n\nrule b\n  then g\n  unless c\n\nrule c\n  then h\n\nrule d\n  then P(x, act)\n")
    result = evaluate(files)
    assert result.defeated == {"b"}
    assert len(result.unresolved) == 1


def test_chained_derivation_reaches_the_norm():
    files = _corpus("rule a\n  then parent(p, q)\n\nrule b\n  if parent(X, Y)\n  then guardian(X, Y)\n\nrule c\n  if guardian(X, Y)\n  then O(X, care(Y))\n")
    assert [str(c.norm) for c in evaluate(files).norms] == ["O(p, care(q))"]


def test_negation_is_left_to_the_asp_backend():
    files = _corpus("rule a\n  then f(x)\n\nrule b\n  if f(X), not g(X)\n  then h(X)\n")
    with pytest.raises(UnsupportedRule):
        evaluate(files)


def test_pilot_source_text_matches_law_commission_clause(pilot):
    import json

    from conftest import REPO

    en = REPO / "data" / "corpus" / "np" / "constitution" / "constitution-of-nepal-2072" / "en.jsonl"
    if not en.exists():
        pytest.skip("clause files not generated (python -m app.corpus.constitution)")
    text = {}
    for line in en.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        text[rec["id"]] = rec["text"]
    for rf in pilot:
        src = rf.header["source"]
        assert src["clause"] in text, src["clause"]
        assert src["text"] == text[src["clause"]], src["clause"]
