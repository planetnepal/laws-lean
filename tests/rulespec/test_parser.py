from __future__ import annotations

import pytest

from app.rulespec import Atom, Compound, Const, Norm, RuleSpecError, Var, dump, parse_text
from app.rulespec.parser import parse_head


def test_parses_header_and_body(valid_text):
    rf = parse_text(valid_text, "valid.rule")
    assert rf.id == "np.test.art1.1"
    assert rf.encoding == "deontic"
    assert rf.priority == 50
    assert rf.header["source"]["span"] == [10, 25]
    (rule,) = rf.rules
    assert rule.label == "t_office"
    assert rule.conditions == (Atom("holds_office", (Var("A"), Var("O"))),)
    assert rule.head == Norm("O", Var("A"), Compound("report", (Var("O"),)))
    assert rule.priority is None and rf.effective_priority(rule) == 50
    assert rule.line == 20  # 1-based line of `rule t_office`


def test_terms_constants_ints_and_compounds():
    head = parse_head("P(federation, levy(tax, 12))")
    assert head == Norm("P", Const("federation"), Compound("levy", (Const("tax"), Const("12"))))


def test_dyadic_head_with_given_conditions():
    head = parse_head("O(A, file(R) | taxpayer(A), not exempt(A))")
    assert isinstance(head, Norm)
    assert head.given == (Atom("taxpayer", (Var("A"),)), Atom("exempt", (Var("A"),), negated=True))


def test_plain_atom_head_and_lowercase_o_is_a_predicate():
    assert parse_head("o(x)") == Atom("o", (Const("x"),))


def test_multiple_if_lines_conjoin_and_unless_and_priority():
    rf = parse_text(
        "+++\nid = 'np.a.b'\n+++\n"
        "rule r1  # trailing comment\n"
        "  priority 7\n"
        "  if a(X)\n"
        "  if b(X), c\n"
        "  then d(X)\n"
        "  unless r2, r3\n"
    )
    (rule,) = rf.rules
    assert [a.predicate for a in rule.conditions] == ["a", "b", "c"]
    assert rule.unless == ("r2", "r3")
    assert rule.priority == 7


@pytest.mark.parametrize(
    ("text", "fragment"),
    [
        ("id = 1\n+++\n", "header fence"),
        ("+++\nid = 'x'\nrule r\n", "not closed"),
        ("+++\nid = \n+++\n", "not valid TOML"),
        ("+++\n+++\nwhen a\n", "unknown keyword"),
        ("+++\n+++\nif a\n", "before any 'rule'"),
        ("+++\n+++\nrule r\n  if a\n", "has no 'then'"),
        ("+++\n+++\nrule r\n  then a\n  then b\n", "exactly one 'then'"),
        ("+++\n+++\nrule R1\n  then a\n", "bad rule label"),
        ("+++\n+++\nrule r\n  priority high\n  then a\n", "priority must be an integer"),
        ("+++\n+++\nrule r\n  priority 1\n  priority 2\n  then a\n", "priority given twice"),
        ("+++\n+++\nrule r\n  then a(x;\n", "unexpected character"),
        ("+++\n+++\nrule r\n  then Foo(x)\n", "lowercase"),
        ("+++\n+++\nrule r\n  then not a\n", "cannot be negated"),
        ("+++\n+++\nrule r\n  then O(a)\n", "expected ','"),
        ("+++\n+++\nrule r\n  then a(X(y))\n", "cannot take arguments"),
        ("+++\n+++\nrule r\n  then a b\n", "unexpected 'b'"),
        ("+++\n+++\nrule r\n  then a\n  unless Bad\n", "bad label"),
    ],
)
def test_parse_errors_are_rejected_with_location(text, fragment):
    with pytest.raises(RuleSpecError) as info:
        parse_text(text, "bad.rule")
    assert fragment in str(info.value)
    assert info.value.line is not None
    assert "bad.rule" in str(info.value)


def test_dump_round_trips(valid_text):
    rf = parse_text(valid_text)
    again = parse_text(dump(rf))
    assert again.header == rf.header
    assert [(r.label, r.head, r.conditions, r.unless, r.priority) for r in again.rules] == [
        (r.label, r.head, r.conditions, r.unless, r.priority) for r in rf.rules
    ]


def test_dump_round_trips_unicode_and_quotes():
    rf = parse_text('+++\ntitle = "धारा ५७ \\"quoted\\""\n[source]\nspan = [0, 3]\n+++\nrule r\n  then a\n')
    assert parse_text(dump(rf)).header == rf.header
