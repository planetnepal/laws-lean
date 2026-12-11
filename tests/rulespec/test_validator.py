from __future__ import annotations

import copy
from dataclasses import replace

import pytest
from conftest import make

from app.rulespec import parse_text, validate_corpus, validate_file
from app.rulespec.validate import load_corpus, load_file


def codes(issues):
    return sorted({i.code for i in issues if i.severity == "error"})


def test_valid_file_has_no_issues(valid_rf):
    assert validate_file(valid_rf) == []


def test_make_helper_is_valid():
    assert validate_file(parse_text(make())) == []


# --------------------------------------------------------------------------- priority


@pytest.mark.parametrize("bad", [-1, 1001, "high", True, 1.5])
def test_rejects_bad_header_priority(valid_rf, bad):
    valid_rf.header["priority"] = bad
    assert codes(validate_file(valid_rf)) == ["priority"]


@pytest.mark.parametrize("good", [0, 1000])
def test_accepts_priority_bounds(valid_rf, good):
    valid_rf.header["priority"] = good
    assert validate_file(valid_rf) == []


def test_rejects_bad_rule_priority():
    rf = parse_text(make(body="rule r\n  priority 5000\n  then f(a)\n"))
    issues = validate_file(rf)
    assert codes(issues) == ["priority"]
    assert issues[0].line is not None


def test_missing_priority_is_rejected(valid_rf):
    del valid_rf.header["priority"]
    assert codes(validate_file(valid_rf)) == ["header-missing-key"]


# --------------------------------------------------------------------------- source span


def test_rejects_missing_source(valid_rf):
    del valid_rf.header["source"]
    assert codes(validate_file(valid_rf)) == ["source-missing"]


def test_rejects_missing_span(valid_rf):
    del valid_rf.header["source"]["span"]
    assert codes(validate_file(valid_rf)) == ["span-missing"]


@pytest.mark.parametrize("span", [[5, 5], [9, 2], [-1, 14], [0], "0-15", [0, 15.0]])
def test_rejects_malformed_span(valid_rf, span):
    valid_rf.header["source"]["span"] = span
    assert codes(validate_file(valid_rf)) == ["span"]


def test_rejects_span_that_does_not_match_text(valid_rf):
    valid_rf.header["source"]["span"] = [10, 24]
    assert codes(validate_file(valid_rf)) == ["span-text-mismatch"]


def test_rejects_empty_source_text(valid_rf):
    valid_rf.header["source"]["text"] = "   "
    valid_rf.header["source"]["span"] = [0, 3]
    assert codes(validate_file(valid_rf)) == ["source-text"]


def test_rejects_undated_version_and_unknown_source_key(valid_rf):
    valid_rf.header["source"]["version"] = "latest"
    valid_rf.header["source"]["page"] = 3
    assert codes(validate_file(valid_rf)) == ["source-type", "source-unknown-key"]


# --------------------------------------------------------------------------- encoding, status, header


@pytest.mark.parametrize("bad", ["standard", "Deontic", "", 1])
def test_rejects_unknown_encoding(valid_rf, bad):
    valid_rf.header["encoding"] = bad
    assert codes(validate_file(valid_rf)) == ["encoding"]


def test_accepts_dyadic_encoding():
    rf = parse_text(make(encoding="dyadic", body="rule r\n  then O(A, pay(A) | owes(A))\n"))
    assert validate_file(rf) == []


def test_deontic_rejects_dyadic_form():
    rf = parse_text(make(body="rule r\n  then O(A, pay(A) | owes(A))\n"))
    assert codes(validate_file(rf)) == ["encoding-form"]


def test_dyadic_rejects_if_on_a_norm():
    rf = parse_text(make(encoding="dyadic", body="rule r\n  if owes(A)\n  then O(A, pay(A))\n"))
    assert codes(validate_file(rf)) == ["encoding-form"]


def test_dyadic_allows_if_on_a_plain_fact():
    rf = parse_text(make(encoding="dyadic", body="rule r\n  if owes(A)\n  then debtor(A)\n"))
    assert validate_file(rf) == []


def test_rejects_unknown_status_schema_id_kind_and_key(valid_rf):
    valid_rf.header.update(status="approved", schema="v2", id="Bad ID", kind="vibes", colour="red")
    assert codes(validate_file(valid_rf)) == ["header-unknown-key", "id", "kind", "schema", "status"]


def test_formal_needs_signoff_and_verified_source(valid_rf):
    valid_rf.header["status"] = "formal"
    issues = validate_file(valid_rf)
    assert codes(issues) == ["status"]
    assert len(issues) == 2  # no signoff, source not verified


def test_formal_with_signoff_and_verified_source_passes(valid_rf):
    valid_rf.header["status"] = "formal"
    valid_rf.header["source"]["verified"] = True
    valid_rf.header["signoff"] = {"by": "A. Reviewer", "date": "2026-12-11"}
    assert validate_file(valid_rf) == []


def test_bad_signoff_is_rejected(valid_rf):
    valid_rf.header["signoff"] = {"by": "", "date": "yesterday", "stamp": 1}
    assert codes(validate_file(valid_rf)) == ["signoff"]


def test_llm_output_must_be_llm_suggested_until_signoff(valid_rf):
    valid_rf.header["provenance"] = {"author": "llm", "model": "local-model"}
    assert codes(validate_file(valid_rf)) == ["status"]  # still "draft"
    valid_rf.header["status"] = "llm-suggested"
    assert validate_file(valid_rf) == []


def test_llm_suggested_requires_llm_author_and_model(valid_rf):
    valid_rf.header["status"] = "llm-suggested"
    assert codes(validate_file(valid_rf)) == ["status"]
    valid_rf.header["provenance"] = {"author": "llm"}
    assert codes(validate_file(valid_rf)) == ["provenance"]


# --------------------------------------------------------------------------- body


def test_rejects_unsafe_head_variable():
    rf = parse_text(make(body="rule r\n  if a(X)\n  then O(Y, act(X))\n"))
    issues = validate_file(rf)
    assert codes(issues) == ["unsafe-variable"]
    assert "Y" in issues[0].message


def test_negated_condition_does_not_bind_variables():
    rf = parse_text(make(body="rule r\n  if not a(X)\n  then b(X)\n"))
    assert codes(validate_file(rf)) == ["unsafe-variable"]


def test_rejects_duplicate_labels_and_self_exception():
    rf = parse_text(make(body="rule r\n  then a\n\nrule r\n  then b\n  unless r\n"))
    assert codes(validate_file(rf)) == ["label-duplicate", "unless-self"]


def test_rejects_empty_body():
    assert codes(validate_file(parse_text(make(body="")))) == ["body-empty"]


def test_collects_every_issue_not_just_the_first(valid_rf):
    valid_rf.header["priority"] = -5
    valid_rf.header["encoding"] = "modal"
    del valid_rf.header["source"]["span"]
    assert codes(validate_file(valid_rf)) == ["encoding", "priority", "span-missing"]


# --------------------------------------------------------------------------- corpus


def _file(pid, body, encoding="deontic"):
    return parse_text(make(body=body, encoding=encoding, id=f'"{pid}"'), f"{pid}.rule")


def test_corpus_rejects_duplicate_ids_and_labels():
    a = _file("np.t.a", "rule r\n  then a\n")
    b = _file("np.t.a", "rule r\n  then b\n")
    assert codes(validate_corpus([a, b])) == ["id-duplicate", "label-duplicate"]


def test_same_id_in_two_encodings_is_allowed():
    a = _file("np.t.a", "rule r\n  then a\n")
    b = _file("np.t.a", "rule r\n  then a\n", encoding="dyadic")
    assert validate_corpus([a, b]) == []


def test_corpus_resolves_cross_file_exceptions():
    a = _file("np.t.a", "rule r1\n  then a\n  unless r2\n")
    b = _file("np.t.b", "rule r2\n  then b\n")
    assert validate_corpus([a, b]) == []
    assert codes(validate_corpus([a])) == ["unless-unknown"]


def test_corpus_rejects_exception_cycles():
    a = _file("np.t.a", "rule r1\n  then a\n  unless r2\n")
    b = _file("np.t.b", "rule r2\n  then b\n  unless r3\n\nrule r3\n  then c\n  unless r1\n")
    issues = validate_corpus([a, b])
    assert codes(issues) == ["unless-cycle"]
    assert len([i for i in issues if i.code == "unless-cycle"]) == 1


def test_load_file_reports_parse_errors_as_issues(tmp_path):
    bad = tmp_path / "bad.rule"
    bad.write_text("not a rule file\n")
    rf, issues = load_file(bad)
    assert rf is None and codes(issues) == ["parse"]
    good = tmp_path / "good.rule"
    good.write_text(make())
    rf, issues = load_file(good)
    assert rf is not None and issues == []


def test_load_corpus_walks_directories(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "a.rule").write_text(make(id='"np.t.a"'))
    (tmp_path / "b.rule").write_text(make(id='"np.t.b"', body="rule s\n  then g\n"))
    (tmp_path / "ignored.txt").write_text("x")
    files, issues = load_corpus(tmp_path)
    assert sorted(f.id for f in files) == ["np.t.a", "np.t.b"]
    assert issues == []


def test_validator_does_not_mutate_input(valid_rf):
    before = copy.deepcopy(valid_rf.header)
    validate_file(valid_rf)
    assert valid_rf.header == before
    assert replace(valid_rf.rules[0]) == valid_rf.rules[0]
