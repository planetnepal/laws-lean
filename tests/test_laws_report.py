"""The laws CLI and the static report: deep links resolve, the disclaimer is on every page, no machine paths."""

import json
import re
from pathlib import Path

import pytest

from app import laws
from app.report import findings as fnd
from app.report import static

ROOT = Path(__file__).resolve().parents[1]


def _finding(cls, key, label, reported_by, rules, readings, witness):
    f = {"class": cls, "finding": key, "document": "d", "label": label, "note": "n", "reported_by": reported_by,
         "rests_on": {"rules": rules, "readings": readings}, "witness": witness, "id": f"{cls}-{key}".replace(" ", "-"),
         "checkers_covering": fnd.COVERS[cls]}
    f["status"], f["confidence"] = fnd.status_of(f), fnd.confidence_of(f)
    return f


@pytest.fixture(scope="module")
def report(tmp_path_factory):
    run = tmp_path_factory.mktemp("run")
    F = [
        _finding("C2", "e002", "genuine", ["clingo", "lean"],
                 {"np.constitution.sch5.1": "formal", "np.constitution.sch6.1": "formal", "np.ontology.e002": "formal"},
                 {"C-excl-excl": "signed"},
                 {"kind": "conflict", "edge_rule": "np.ontology.e002", "edge_confidence": "high", "item": "sch5.1",
                  "level": "federation", "rule": "np.constitution.sch5.1#a", "other_item": "sch6.1", "other_level": "province",
                  "other_rule": "np.constitution.sch6.1#b", "why": "no rule"}),
        _finding("C3", "s11.2.d.4", "not yet labelled", ["lean"], {"np.lgoa.s11.2.d": "formal"}, {"C3-breadth": "pending"},
                 {"kind": "uncovered", "function": "s11.2.d.4", "uncovered_under": ["narrow"], "found_by_reading_of": ["np.lgoa.s11.2.d"]}),
        _finding("F1", "s7.2 empty local column", "false", ["lean", "z3"], {"np.igfa.s7.2": "dismissed"}, {"F1-affected": "signed"},
                 {"kind": "no answer", "inputs": [{"input": {"provision": "s7.2"}, "readings": {}, "no_answer_for": {"pool": "1"}}]}),
    ]
    data = {"findings": F, "precision": fnd.gold.precision(F, fnd.CHECKERS), "sensitivity_queries": 3, "readings": fnd.readings()}
    (run / "findings.json").write_text(json.dumps(data), encoding="utf-8")
    meta = {"run_id": "test", "commit": "abc1234", "commit_full": "abc1234" * 5, "steps": [{"name": "lean", "result": "ok", "rc": 0, "seconds": 1}]}
    (run / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    out = run / "out"
    static.write(run, out, "https://github.com/example/repo")
    return out


def test_labels():
    g = _finding("C2", "x", "genuine", ["lean", "clingo"], {"r": "formal"}, {"d": "signed"}, {})
    assert (g["status"], g["confidence"]) == ("formal", "high")
    m = _finding("C2", "x", "genuine", ["lean"], {"r": "formal"}, {"d": "signed"}, {})
    assert m["confidence"] == "medium"
    u = _finding("C2", "x", "not yet labelled", ["lean", "clingo"], {"r": "llm-suggested"}, {}, {})
    assert (u["status"], u["confidence"]) == ("llm-suggested", "medium")
    h = _finding("C3", "x", "not yet labelled", ["lean"], {"r": "formal"}, {"d": "pending"}, {})
    assert (h["status"], h["confidence"]) == ("heuristic", "low")


def test_pages_and_links(report):
    pages = {p.name: p.read_text(encoding="utf-8") for p in report.glob("*.html")}
    assert set(pages) == {"index.html", "arguments.html", "rules.html", "corpus.html", "run.html"}
    ids = {n: set(re.findall(r'\bid="([^"]+)"', t)) for n, t in pages.items()}
    for name, text in pages.items():
        assert static.DISCLAIMER in text.replace("&#x27;", "'"), name
        for page, frag in re.findall(r'href="([a-z]+\.html)?#([^"]+)"', text):
            assert frag in ids[page or name], f"{name}: broken link {page}#{frag}"


def test_finding_links_its_rules_readings_and_witness(report):
    idx = (report / "index.html").read_text(encoding="utf-8")
    art = re.search(r'<article id="C2-e002">.*?</article>', idx, re.S).group(0)
    for r in ("np.constitution.sch5.1", "np.constitution.sch6.1", "np.ontology.e002"):
        assert f'href="rules.html#rule-{r}"' in art
    assert 'href="index.html#reading-C-excl-excl"' in art and "Conflict witness" in art and "counter-argument" in art
    assert 'href="arguments.html#arg-C2-e002"' in art
    assert 'id="F1-s7.2-empty-local-column"' in idx and "Counterexample" in idx
    dismissed = re.search(r'<section id="dismissed">.*?</section>', idx, re.S).group(0)
    assert 'href="#F1-s7.2-empty-local-column"' in dismissed


def test_rules_page_quotes_and_links(report):
    rules = (report / "rules.html").read_text(encoding="utf-8")
    assert "प्रदेश तथ्यांक" in rules  # sch6.6, quoted by its .rule file
    assert "https://github.com/example/repo/blob/" in rules and "official source" in rules
    assert rules.count("<article ") == len(fnd.rule_files())


def test_no_machine_paths(report):
    for p in report.iterdir():
        text = p.read_text(encoding="utf-8")
        assert not re.search(r"/Users/|/home/|/var/folders|/private/", text), p.name
    assert json.loads((report / "findings.json").read_text(encoding="utf-8"))["disclaimer"] == static.DISCLAIMER


def test_cli_views(capsys):
    assert laws.main(["classify"]) == 0
    assert "no automatic classifier" in capsys.readouterr().out
    assert laws.main(["provisions"]) == 0
    assert laws.main(["encode"]) == 0


def test_report_from_real_findings(tmp_path):
    """Witnesses from the real rules (clingo's findings, no Lean build needed) produce no broken links."""
    data = fnd.clingo_c.Data()
    F = fnd.collect({"clingo": fnd.gold.clingo_findings(data, fnd.clingo_c.properties(data))})
    assert F["findings"] and all({"witness", "status", "confidence"} <= set(f) for f in F["findings"])
    (tmp_path / "findings.json").write_text(json.dumps(F), encoding="utf-8")
    (tmp_path / "meta.json").write_text(json.dumps({"run_id": "t", "commit": "c", "commit_full": "c", "steps": []}), encoding="utf-8")
    static.write(tmp_path, tmp_path / "out", None)
    pages = {p.name: p.read_text(encoding="utf-8") for p in (tmp_path / "out").glob("*.html")}
    ids = {n: set(re.findall(r'\bid="([^"]+)"', t)) for n, t in pages.items()}
    broken = [(n, pg, f) for n, t in pages.items() for pg, f in re.findall(r'href="([a-z]+\.html)?#([^"]+)"', t) if f not in ids[pg or n]]
    assert not broken
