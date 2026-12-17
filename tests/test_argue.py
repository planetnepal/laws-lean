"""Phase 2 argument mapping and encoding/reading divergence tests (laws-lean-39m)."""

import json
from pathlib import Path

from app import laws
from app.argue import analyze_divergence, build_argument_map, draft_counter_argument
from app.report import findings as fnd
from app.rulespec.encoding import to_dyadic
from app.rulespec.parser import parse_text

DEONTIC_RULE = """+++
schema = "laws-lean/rule@0"
id = "np.test.art57.1"
title = "Test conditional norm"
encoding = "deontic"
status = "draft"
priority = 100
kind = "competence"

[source]
corpus = "np"
document = "constitution"
version = "2020-06-18"
clause = "art57.1"
span = [0, 10]
text = "0123456789"
language = "en"
verified = false
+++

rule art57_1_power
  if listed(schedule5, X)
  then P(federation, legislate(X))
"""

RIGHTS_RULE = """+++
schema = "laws-lean/rule@0"
id = "np.test.art17.2"
title = "Freedom of opinion and expression"
encoding = "deontic"
status = "draft"
priority = 100
kind = "open-textured-right"

[source]
corpus = "np"
document = "constitution"
version = "2020-06-18"
clause = "art17.2.a"
span = [0, 10]
text = "0123456789"
language = "en"
verified = false
+++

rule art17_2_a_expr
  then right(citizen, expression)
"""


def test_encoding_divergence_detects_matched_and_edited_dyadic():
    deo = parse_text(DEONTIC_RULE)
    dya_match = to_dyadic(deo)

    div_clean = analyze_divergence([deo], {"findings": [], "readings": {}}, dyadic_files=[dya_match])
    assert div_clean["encoding"]["paired"] == 1
    assert div_clean["encoding"]["norm_rules"] == 2
    assert div_clean["encoding"]["substantive_divergences"] == []

    # Edit priority on the dyadic twin -> must surface as a substantive `rule-differs` divergence
    dya_diff = to_dyadic(deo)
    dya_diff.header["priority"] = 200
    div_diff = analyze_divergence([deo], {"findings": [], "readings": {}}, dyadic_files=[dya_diff])
    subs = div_diff["encoding"]["substantive_divergences"]
    assert len(subs) == 1
    assert subs[0]["kind"] == "rule-differs" and subs[0]["id"] == "np.test.art57.1"


def test_rights_clauses_are_argument_only_never_verified():
    rf = parse_text(RIGHTS_RULE)
    arg_map = build_argument_map({"findings": [], "readings": {}}, {rf.id: rf}, corpus_root=Path("/nonexistent"))
    assert len(arg_map["rights_nodes"]) == 1
    node = arg_map["rights_nodes"][0]
    assert node["status"] == "argument-only"
    assert node["verifiable"] is False
    assert node["attacks"] and node["defenses"] and node["strongest_counter"]


def test_real_findings_every_node_has_attack_defense_and_counter():
    data = fnd.clingo_c.Data()
    F = fnd.collect({"clingo": fnd.gold.clingo_findings(data, fnd.clingo_c.properties(data))})
    files = fnd.rule_files()
    arg_map = build_argument_map(F, files)
    assert arg_map["summary"]["finding_nodes"] == len(F["findings"])
    assert arg_map["summary"]["findings_with_counter_argument"] == len(F["findings"])
    for node in arg_map["nodes"]:
        assert node["attacks"], node["id"]
        assert node["defenses"], node["id"]
        assert node["strongest_counter"], node["id"]
        assert node["clause_refs"], node["id"]
    for rnode in arg_map["rights_nodes"]:
        assert rnode["status"] == "argument-only" and rnode["verifiable"] is False


def test_draft_counter_argument_with_standin_model():
    node = {
        "id": "arg-C2-e002",
        "title": "C2 e002: overlap",
        "claim": "Exclusive lists overlap.",
        "witness_summary": "sch5.1 vs sch6.1",
        "clause_refs": [{"document": "constitution", "clause": "sch5.1", "rule_id": "np.constitution.sch5.1", "quote": "test"}],
    }

    def fake_ask(_prompt):
        return json.dumps({
            "ground": "pith_and_substance",
            "strength": "strong",
            "summary": "Courts separate national security from local municipal order under pith-and-substance doctrine.",
        }), "stand-in-model"

    edge = draft_counter_argument(node, ask=fake_ask)
    assert edge.stance == "attack"
    assert edge.status == "llm-suggested"
    assert edge.provenance == {"author": "llm", "model": "stand-in-model"}
    assert edge.strength == "strong" and "pith-and-substance" in edge.summary


def test_laws_argue_cli(tmp_path, capsys):
    out = tmp_path / "arguments.json"
    rc = laws.main(["argue", "--out", str(out)])
    assert rc == 0
    assert out.exists()
    text = capsys.readouterr().out
    assert "arguments:" in text and "divergence:" in text
    loaded = json.loads(out.read_text(encoding="utf-8"))
    assert loaded["summary"]["finding_nodes"] > 0
    assert loaded["summary"]["finding_nodes"] == loaded["summary"]["findings_with_counter_argument"]
