"""Tests for app.corpus.repair: rules on inline examples, `text` untouched, held-out accuracy."""

import os
from pathlib import Path

import pytest

from app.corpus import common, repair, repair_eval
from app.corpus.common import Clause

# Clean words standing in for the trained model in the unit tests (the examples come from
# data/versions/fetch-reports/*.md and the Law Commission Constitution PDF).
CLEAN = ["विषय जिल्ला बमोजिम प्रतिशत नियम निर्वाचन सेवा हुनेछ तथा गर्ने पर्ने कार्य सहित व्यवस्था "
         "समिति गाउँपालिका प्रतिकूल नियमन"]
MODEL = repair.Model(CLEAN)


@pytest.mark.parametrize("raw,clean", [
    ("जजल्ला", "जिल्ला"),          # ि drawn before its consonant, shown as ज
    ("बमोजजम", "बमोजिम"),
    ("प्रमतशत", "प्रतिशत"),         # म = ि-glyph, then त
    ("मनयम", "नियम"),               # ि-glyph before the consonant moves behind it
    ("िुनेछ", "हुनेछ"),             # the codepoint ि stands for ह
    ("िथा", "तथा"),                 # ... for त
    ("सेिा", "सेवा"),               # ... for व
    ("कायव", "कार्य"),              # व after a syllable is its reph
    ("गने", "गर्ने"),               # reph lost altogether
    ("विर्य", "विषय"),               # ष comes out as र्
    ("गाउँपार्लका", "गाउँपालिका"),  # the other PDFs: ि drawn as र् before its consonant
])
def test_words(raw, clean):
    assert repair.repair(raw, MODEL) == clean


def test_prepass_rules():
    assert repair.repair("प्राप् ि", repair.Model(["प्राप्त"])) == "प्राप्त"   # gap after halant
    assert repair.repair(")२(", MODEL) == "(२)"                                  # reversed bracket
    assert repair.repair("१२३ (४)", MODEL) == "१२३ (४)"                          # digits and structure survive
    assert repair.repair("पााँच", repair.Model([])) .count("ाा") == 0           # doubled vowel sign


def test_channel_table_is_documented():
    assert all(why for *_, why in repair.CHANNEL)
    assert all(why for *_, why in repair.PRE_RULES)


def _clause(text, quality="garbled"):
    return Clause(id="s1", seq=1, doc="d", lang="ne", level="section", parent=None, number="1",
                  heading=None, text=text, source={"file": "f", "sha256": "x", "locator": "p.1"},
                  version={"as_of": "x"}, text_quality=quality)


def test_text_is_unchanged_and_clean_stays_null():
    garbled, clean = _clause("बमोजजम िुनेछ"), _clause("बमोजिम हुनेछ", "clean")
    before = (garbled.text, clean.text)
    repair.normalise_clauses([garbled, clean])
    assert (garbled.text, clean.text) == before
    assert garbled.text_normalised and garbled.normalised_by.startswith("app.corpus.repair@")
    assert clean.text_normalised is None and clean.normalised_by is None
    common.check([garbled])
    common.check([clean])


def test_check_requires_pairing():
    c = _clause("x")
    c.text_normalised = "y"
    with pytest.raises(ValueError):
        common.check([c])
    c = _clause("x", "clean")
    c.text_normalised, c.normalised_by = "y", "app.corpus.repair@1"
    with pytest.raises(ValueError):
        common.check([c])


def test_normalised_by_omitted_when_unset(tmp_path):
    out = tmp_path / "ne.jsonl"
    common.write_clauses(out, [_clause("x", "clean")])
    row = common.read_clauses(out)[0]
    assert row["text_normalised"] is None and "normalised_by" not in row


def _raw_dir():
    cand = [os.environ.get("LAWS_LEAN_RAW"),
            "/Users/lexlapax/projects/planetnepal/laws-lean/data/corpus/np/raw", str(common.RAW)]
    for c in cand:
        if c and (Path(c) / repair_eval.PDF).exists():
            return Path(c)
    return None


@pytest.mark.skipif(_raw_dir() is None or not repair_eval.CLEAN.exists(),
                    reason="raw Constitution PDF or clean Constitution extract absent")
def test_heldout_cer_improves():
    units = repair_eval.pairs(_raw_dir())
    train, held = repair_eval.split(units)
    sample = held[::6]                        # every sixth held-out unit keeps the test short
    model = repair.Model([units[k][1] for k in train])
    r = repair_eval.score(units, model, sample)
    # measured on the full held-out half: CER 0.180 -> 0.0175, word accuracy 0.48 -> 0.96 (see app/corpus/repair_eval.py)
    assert r["cer_repaired"] < 0.2 * r["cer_raw"]
    assert r["cer_repaired"] < 0.04
    assert r["wacc_repaired"] > r["wacc_raw"] + 0.35
