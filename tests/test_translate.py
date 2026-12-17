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
    # Multiple JSON objects / trailing braces still decode the object carrying "facts"
    multi = '{"facts": [{"fact": "holder(s5_2, local)", "quote": "x"}]}\nNote: {extra}'
    assert D.parse_answer(multi)[0]["fact"] == "holder(s5_2, local)"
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


def test_quote_prefix_normalization():
    shown = [("s11.2.i", "आधारभूत स्वास्थ्य र सरसफाई")]
    src = "आधारभूत स्वास्थ्य र सरसफाई"
    preds = {"names": 2}
    # Copying the shown prompt line `<cid>: <text>` verbatim is accepted and cleaned
    head, why = D.check_fact(
        {"fact": "names(s11_2_i, item(8, 9))", "quote": "s11.2.i: आधारभूत स्वास्थ्य र सरसफाई"},
        preds, src, shown_lines=shown,
    )
    assert head is not None and why == ""
    assert D._match_quote("s11.2.i: आधारभूत स्वास्थ्य र सरसफाई", src, shown) == "आधारभूत स्वास्थ्य र सरसफाई"

    # Bare clause ID or fabricated text after `<cid>:` is still rejected
    for bad in ("s11.2.i", "s11.2.i:", "s11.2.i: fabricated text"):
        head, why = D.check_fact({"fact": "names(s11_2_i, item(8, 9))", "quote": bad}, preds, src, shown_lines=shown)
        assert head is None and why == "quote is not in the clause text"


def test_parse_reader():
    from app.translate.review import parse_reader

    assert parse_reader("claude") == ("claude", None, None)
    assert parse_reader("agy:gemini-4-neon-low") == ("agy", "gemini-4-neon-low", None)
    assert parse_reader("codex:gpt-6.2-sol:low") == ("codex", "gpt-6.2-sol", "low")
    assert parse_reader("pi:openrouter/google/gemma-4-31b-it:free:high") == (
        "pi", "openrouter/google/gemma-4-31b-it:free", "high"
    )
    with pytest.raises(ValueError):
        parse_reader("unknown:foo")


@needs_corpus
def test_dual_draft_and_signoff_flow(tmp_path):
    from app.translate import __main__ as M
    from app.translate.review import ReviewError, dismiss_rule, dual_draft, promote_rule, render_queue_markdown, scan_queue

    def p_ask(_prompt):
        return json.dumps({"facts": [
            {"fact": "share(s7_2, federation, 50)", "quote": "s7.2: ..."},  # rejected (wrong quote)
            {"fact": "share(s7_2, province, 25)", "quote": "पत्तारोहण ५० २५ २५"},
            {"fact": "share(s7_2, local, 25)", "quote": "पत्तारोहण ५० २५ २५"},
        ]}, ensure_ascii=False), "primary-m"

    def s_ask(_prompt):
        return json.dumps({"facts": [
            {"fact": "share(s7_2, province, 25)", "quote": "पत्तारोहण ५० २५ २५"},
            {"fact": "holder(s7_2, federation)", "quote": "नेपाल सरकार"},
        ]}, ensure_ascii=False), "secondary-m"

    dd = dual_draft("f1", "s7.2", p_ask, s_ask, parallel=False)
    assert dd.needs_review is True
    assert [f["fact"] for f in dd.agreed] == ["share(s7_2, province, 25)"]
    assert [f["fact"] for f in dd.primary_only] == ["share(s7_2, local, 25)"]
    assert [f["fact"] for f in dd.secondary_only] == ["holder(s7_2, federation)"]
    assert "# [primary-only: primary-m]" in dd.text
    assert "# [secondary-only: secondary-m]" in dd.text

    # Queue markdown puts disagreements first
    md = render_queue_markdown([dd.to_record()])
    assert "## Disagreements requiring review" in md and "share(s7_2, local, 25)" in md

    # Save draft and test queue -> promote -> queue
    draft_path = tmp_path / "s7-2.rule"
    draft_path.write_text(dd.text, encoding="utf-8")
    q1 = scan_queue([tmp_path])
    assert q1["counts"]["llm-suggested"] == 1 and q1["counts"]["formal"] == 0

    promoted_path = tmp_path / "promoted.rule"
    promote_rule(draft_path, by="Sandeep Puri", note="verified against IGFA s7(2)", dest=promoted_path, signoff_date="2026-12-17")
    rf = parse_text(promoted_path.read_text(encoding="utf-8"), promoted_path)
    assert not has_errors(validate_file(rf))
    assert rf.header["status"] == "formal"
    assert rf.header["source"]["verified"] is True
    assert rf.header["signoff"] == {"by": "Sandeep Puri", "date": "2026-12-17", "note": "verified against IGFA s7(2)"}
    assert rf.header["provenance"]["model"] == "primary-m + secondary-m"
    assert "# quote: पत्तारोहण ५० २५ २५" in promoted_path.read_text(encoding="utf-8")

    # Cannot promote an already-formal rule
    with pytest.raises(ReviewError):
        promote_rule(promoted_path, by="Sandeep Puri", note="again")

    # Dismiss flow
    dismissed_path = tmp_path / "dismissed.rule"
    dismiss_rule(draft_path, by="Sandeep Puri", reason="superseded by manual encoding", dest=dismissed_path, signoff_date="2026-12-17")
    rf_d = parse_text(dismissed_path.read_text(encoding="utf-8"), dismissed_path)
    assert not has_errors(validate_file(rf_d))
    assert rf_d.header["status"] == "dismissed"
    assert rf_d.header["signoff"]["note"] == "superseded by manual encoding"

    # CLI queue command runs cleanly on data/rules/np
    assert M.main(["queue", str(tmp_path)]) == 0


@needs_corpus
def test_unsigned_slice_draft_and_laws_encode(monkeypatch, tmp_path):
    from app import laws
    from app.translate.review import promote_rule

    def fake_ask(_prompt):
        return json.dumps({"facts": [
            {"fact": "within(art274_3, publish_for_public_notice, 30, days, introduction)",
             "quote": "तीस दिनभित्र सर्वसाधारण जनताको जानकारीका लागि सार्वजनिक रूपमा प्रकाशन गर्नु पर्नेछ"},
        ]}, ensure_ascii=False), "stand-in"

    monkeypatch.setitem(D.BACKENDS, "agy", lambda prompt, timeout=600, log=print, *, model=None, effort=None: fake_ask(prompt))
    rc = laws.main(["encode", "--draft", "constitution/art273-274", "--clause", "art274.3",
                    "--primary", "agy:m1", "--secondary", "agy:m2", "--out", str(tmp_path)])
    assert rc == 0
    draft_file = tmp_path / "drafts" / "constitution_art273-274_art274.3.rule"
    assert draft_file.exists()
    rf = parse_text(draft_file.read_text(encoding="utf-8"), draft_file)
    assert not has_errors(validate_file(rf))
    assert rf.header["source"]["document"] == "constitution" and rf.header["source"]["clause"] == "art274.3"
    # Verify corpus span check passes on real Constitution corpus!
    promoted = tmp_path / "art274-3.rule"
    promote_rule(draft_file, by="Sandeep Puri", note="verified Art 274(3)", dest=promoted, signoff_date="2026-12-17")
    assert not has_errors(validate_file(parse_text(promoted.read_text(encoding="utf-8"), promoted)))


def test_signed_off_action_list_is_enforced():
    sl = D.slices()["constitution/art273-274"]
    fixed = D.fixed_constants(sl)
    actions, units = set(sl["constants"]["ACTION"]), {"days", "months"}
    assert set(fixed) == {"may", "must", "within", "lasts", "threshold", "of_bodies", "no_amendment_against"} and fixed["may"][1] == set(sl["constants"]["ACTOR"])
    starts = set(sl["constants"]["START"])
    assert fixed["may"][2] == actions and fixed["within"] == {1: actions, 3: units, 4: starts} and fixed["lasts"] == {3: units, 4: starts}
    assert D.check_fact({"fact": "within(art274_10, authenticate_bill, 15, weeks, receipt)", "quote": "घोषणा"},
                        D.predicates(sl), "घोषणा", fixed=fixed)[0] is None
    preds = D.predicates(sl)
    ok, why = D.check_fact({"fact": "may(art273_1, president, declare_emergency)", "quote": "घोषणा"}, preds,
                           "संकटकालीन अवस्थाको घोषणा", fixed=fixed)
    assert ok is not None and why == ""
    bad, why = D.check_fact({"fact": "may(art273_1, president, proclaim_emergency)", "quote": "घोषणा"}, preds,
                            "संकटकालीन अवस्थाको घोषणा", fixed=fixed)
    assert bad is None and "signed-off list" in why
    assert D.fixed_constants(D.slices()["f1"]) == {}
