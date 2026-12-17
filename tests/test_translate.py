"""Drafting step (app/translate): vocabulary, the source-span check and the draft file, with a stand-in
model so no subscription is needed. Clause text is gitignored, so the drafting tests skip without it."""

import json

import pytest

from app.rulespec.parser import parse_text
from app.rulespec.validate import has_errors, validate_file
from app.translate import draft as D

HAS_CORPUS = (D.CORPUS / "acts/np-igfa-2074/ne.jsonl").exists()
needs_corpus = pytest.mark.skipif(not HAS_CORPUS, reason="clause text not extracted on this machine")


def test_vocabulary_arities():
    sl = D.slices()
    assert D.predicates(sl["f1"]) == {"share": 3, "holder": 2}
    assert D.predicates(sl["c/lgoa"]) == {"function": 2, "names": 2, "uncovered": 1}
    assert D.predicates(sl["f2/fy2083-84"])["surcharge_rate"] == 5


@pytest.mark.parametrize("item,why", [
    ({"fact": "share(s5_2, local, 60)", "quote": "साठ्ठी प्रतिशत"}, ""),
    ({"fact": "share(s5_2, local, 60)", "quote": "सत्तरी प्रतिशत"}, "quote is not in the clause text"),
    ({"fact": "share(s5_2, local, 60)", "quote": ""}, "has no quote"),
    ({"fact": "share(s5_2, local)", "quote": "साठ्ठी प्रतिशत"}, "share takes 3 arguments, got 2"),
    ({"fact": "grant(s5_2, local)", "quote": "साठ्ठी प्रतिशत"}, "predicate 'grant' is not in the slice vocabulary"),
    ({"fact": "O(local, deposit)", "quote": "साठ्ठी प्रतिशत"}, "is a norm, not a fact"),
    ({"fact": "share(s5_2,", "quote": "साठ्ठी प्रतिशत"}, "does not parse"),
])
def test_check_fact(item, why):
    head, got = D.check_fact(item, {"share": 3, "holder": 2}, "... साठ्ठी   प्रतिशत रकम ...")
    assert (head is None) == bool(why)
    assert got.startswith(why)


def test_answer_parsing():
    assert D.parse_answer('```json\n{"facts": [{"fact": "holder(s5_2, local)", "quote": "x"}]}\n```')[0]["fact"]
    with pytest.raises(D.ModelError):
        D.parse_answer("no json here")


@needs_corpus
def test_draft_writes_a_valid_llm_suggested_rule():
    prompts = []

    def fake(prompt):
        prompts.append(prompt)
        return json.dumps({"facts": [
            {"fact": "share(s7_2, federation, 50)", "quote": "पत्तारोहण ५० २५ २५"},
            {"fact": "share(s7_2, local, 99)", "quote": "not in the text"},
        ]}, ensure_ascii=False), "stand-in"

    d = D.draft("f1", "s7.2", ask=fake)
    assert "Clauses s7.2 refers to" in prompts[0] and "sch4" in prompts[0]
    assert "Now clause s7.2" in prompts[0] and "Example (signed off). Clause s7.2" not in prompts[0]
    assert [f["fact"] for f in d.accepted] == ["share(s7_2, federation, 50)"]
    assert d.rejected[0]["why"] == "quote is not in the clause text"
    rf = parse_text(d.text)
    assert not has_errors(validate_file(rf))
    assert rf.header["status"] == "llm-suggested" and rf.header["provenance"]["model"] == "stand-in"
    assert "# quote: पत्तारोहण ५० २५ २५" in d.text


@needs_corpus
def test_nothing_accepted_writes_no_file():
    d = D.draft("f1", "s7.2", ask=lambda p: ('{"facts": []}', "stand-in"))
    assert d.text == "" and d.accepted == []


def test_backend_command_builders(monkeypatch):
    seen = []

    def fake_run(cmd, stdin, timeout, log, label, cwd):
        seen.append((cmd, stdin, label))
        if "-o" in cmd:
            from pathlib import Path
            Path(cmd[cmd.index("-o") + 1]).write_text('{"facts": []}', encoding="utf-8")
            return ""
        if "--output-format" in cmd and "json" in cmd:
            return json.dumps([
                {"type": "system", "model": "claude-sonnet-5-5"},
                {"type": "result", "is_error": False, "result": '{"facts": []}'},
            ])
        return '{"facts": []}'

    monkeypatch.setattr(D, "_run", fake_run)

    _, m = D.call_codex("hi", model="gpt-6-luna", effort="low")
    assert m == "gpt-6-luna:low"
    assert "-c" in seen[-1][0] and "model_reasoning_effort=low" in seen[-1][0]

    _, m = D.call_agy("hi", model="gemini-4-hydrogen-low", effort="none")
    assert m == "gemini-4-hydrogen-low:none"
    assert "--effort" in seen[-1][0] and "none" in seen[-1][0]

    _, m = D.call_grok("hi", model="grok-4.7-build-fast", effort="low")
    assert m == "grok-4.7-build-fast:low"
    assert "--reasoning-effort" in seen[-1][0] and "low" in seen[-1][0]

    _, m = D.call_pi("hi", model="macstudio/macstudio-local", effort="off")
    assert m == "macstudio/macstudio-local:off"
    assert "--thinking" in seen[-1][0] and "off" in seen[-1][0]

    _, m = D.call_claude("hi", model="claude-sonnet-5-5", effort="low")
    assert m == "claude-sonnet-5-5:low"
    assert "--effort" in seen[-1][0] and "low" in seen[-1][0]


@needs_corpus
def test_eval_workers_and_resume(monkeypatch, tmp_path):
    from app.translate import __main__ as M

    calls = []

    def fake_backend(prompt, timeout=600, log=print, *, model=None, effort=None):
        calls.append((model, effort))
        return '{"facts": []}', f"{model}:{effort}"

    monkeypatch.setitem(M.BACKENDS, "codex", fake_backend)
    rc = M.main(["eval", "--slice", "f1", "--limit", "2", "--workers", "2",
                 "--backend", "codex", "--model", "fake", "--effort", "low", "--out", str(tmp_path)])
    assert rc == 0 and len(calls) == 2
    assert (tmp_path / "scores.json").exists()

    rc2 = M.main(["eval", "--slice", "f1", "--limit", "2", "--workers", "2", "--resume",
                  "--backend", "codex", "--model", "fake", "--effort", "low", "--out", str(tmp_path)])
    assert rc2 == 0 and len(calls) == 2
