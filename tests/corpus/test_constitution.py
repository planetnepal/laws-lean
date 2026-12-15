"""Tests for the Constitution clause extractor: inline snippets always run; the real raw files are optional."""

import os
import shutil
from pathlib import Path

import pytest

from app.corpus import common, constitution as k

FALLBACK_RAW = Path("/Users/lexlapax/projects/planetnepal/laws-lean/data/corpus/np/raw")


# --------------------------------------------------------------------------- unit tests

def build(lang, lines):
    b = k.Builder(k.NE if lang == "ne" else k.EN, "f", "x", k.lossy_text)
    k.parse_body(b, [(s, f"l{i}") for i, s in enumerate(lines)])
    return b, {c.id: c for c in b.finish()}


NE_LINES = [
    "प्रस्तावना",
    "हामी सार्वभौमसत्तासम्पन्न नेपाली जनता;",
    "भाग–१",
    "प्रारम्भिक",
    " १.  संविधान मूल कानूनः (१) यो संविधान मूल कानून हो ।",
    "   (२) यसको पालना गर्नु कर्तव्य हुनेछ ।",
    " २. क्षेत्रः (१) क्षेत्र देहाय बमोजिम हुनेछः–",
    "(क) पहिलो क्षेत्र,",
    "(ख) दोस्रो क्षेत्र ।",
    "तर धारा १ को उपधारा (२) बमोजिम हुँदैन ।",
    "स्पष्टीकरणः यस धाराको प्रयोजनका लागि क्षेत्र भन्नाले भूमि सम्झनु पर्छ ।",
    "३.सामान्यः यो धाराको मात्र पाठ ।",
    "भाग–२",
    "नागरिकता",
    "४. नागरिकः (१) पहिलो उपधारा ।",
    "तर,",
    "(१) पहिलो खण्ड ।",
    "(२) दोस्रो खण्ड ।",
]

EN_LINES = [
    "Preamble:",
    "WE, THE SOVEREIGN PEOPLE OF NEPAL;",
    "Part-1",
    "Preliminary",
    "1. Constitution as Fundamental Law: (1) This Constitution is the law of",
    "Nepal.",
    "(2) It shall be the duty of every person to uphold it.",
    "2. Territory: (1) The territory shall comprise the following:-",
    "(a) The territory existing at the time,",
    "(b) Such other caste-",
    "based territory.",
    "Provided that nothing in sub-clause",
    "(a) of clause (1) of Article 1 shall apply.",
    "Explanation: For the purposes of this Article, territory means land.",
    "3. General Matters (1) A heading printed without a colon.",
    "4. Citizens: (1) First clause.",
    "Provided that:",
    "(1) first item",
    "(2) second item",
]


def test_ne_hierarchy():
    b, c = build("ne", NE_LINES)
    assert list(c) == ["preamble", "part1", "art1", "art1.1", "art1.2", "art2", "art2.1", "art2.1.a",
                       "art2.1.b", "art2.1.proviso1", "art2.1.explanation1", "art3", "part2", "art4", "art4.1",
                       "art4.1.proviso1", "art4.1.proviso1.1", "art4.1.proviso1.2"]
    assert c["art1"].heading == "संविधान मूल कानून" and c["art1"].parent == "part1" and c["art1"].text == ""
    assert c["art1.1"].text == "यो संविधान मूल कानून हो ।" and c["art1.1"].number == "1"
    assert c["art2.1.b"].number == "b" and c["art2.1.b"].parent == "art2.1"
    assert c["art2.1.proviso1"].level == "proviso" and c["art2.1.proviso1"].parent == "art2.1"
    assert c["art2.1.explanation1"].level == "explanation"
    assert c["art3"].text == "यो धाराको मात्र पाठ ।"
    assert c["art4.1.proviso1.2"].level == "item" and c["art4.1.proviso1.2"].text == "दोस्रो खण्ड ।"
    assert c["part2"].heading == "नागरिकता" and c["art4"].parent == "part2"
    assert c["preamble"].text.startswith("हामी")


def test_en_hierarchy_and_wrapping():
    b, c = build("en", EN_LINES)
    assert list(c) == ["preamble", "part1", "art1", "art1.1", "art1.2", "art2", "art2.1", "art2.1.a", "art2.1.b",
                       "art2.1.proviso1", "art2.1.explanation1", "art3", "art3.1", "art4", "art4.1",
                       "art4.1.proviso1", "art4.1.proviso1.1", "art4.1.proviso1.2"]
    assert c["art1.1"].text == "This Constitution is the law of Nepal."
    assert c["art2.1.b"].text == "Such other caste-based territory."  # compound broken across lines is rejoined
    # a line that starts "(a) of clause (1)..." continues the proviso; it is not a new sub-clause
    assert c["art2.1.proviso1"].text == "Provided that nothing in sub-clause (a) of clause (1) of Article 1 shall apply."
    assert c["art3"].heading == "General Matters"  # heading printed without a colon


def test_markers_out_of_sequence_stay_text():
    b, c = build("en", ["Preamble:", "x", "Part-1", "Title", "1. Heading: (1) one", "(3) not next", "(2) two"])
    assert "art1.3" not in c and c["art1.2"].text == "two"
    assert c["art1.1"].text == "one (3) not next"
    assert len(b.warnings) == 1


def test_lossy_text_flags_broken_layers():
    assert k.lossy_text("abc  def") and k.lossy_text("(cid:12)") and k.lossy_text("a�b")
    assert not k.lossy_text("पूर्ण नेपाली text")


KNOWN = {"art57", "art57.1", "art57.3", "art57.5", "sch5", "sch9", "art58", "part4", "art17.2", "art17.2.a",
         "art17.2.b", "art17.1", "art57.3.a"}


def refs(lang, text, own="art58"):
    return k.find_refs(k.NE if lang == "ne" else k.EN, text, own, KNOWN)


def test_ne_refs():
    assert refs("ne", "धारा ५७ को उपधारा (३) बमोजिम") == ["art57.3"]
    assert refs("ne", "धारा ५७ बमोजिम अनुसूची–५ र अनुसूची-९ मा") == ["art57", "sch5", "sch9"]
    assert refs("ne", "उपधारा (३) वा (५) बमोजिम", own="art57.6") == ["art57.3", "art57.5"]
    assert refs("ne", "धारा ५७ को उपधारा (३) को खण्ड (क) बमोजिम") == ["art57.3.a"]
    assert refs("ne", "खण्ड (क) वा (ख) बमोजिम", own="art17.2") == ["art17.2.a", "art17.2.b"]
    assert refs("ne", "यस भाग र भाग ४ को") == ["part4"]
    assert refs("ne", "उपधारा (९) बमोजिम", own="art57.1") == ["?उपधारा (९)"]  # no such clause
    assert refs("ne", "धारा ९९९ बमोजिम") == ["?धारा ९९९"]
    assert refs("ne", "उपधारा (३) बमोजिम", own="sch5.1") == ["?उपधारा (३)"]  # no article context
    assert refs("ne", "उपधारा सम्बन्धी कुरा र धाराको अर्थ") == []


def test_en_refs():
    assert refs("en", "clause (3) of Article 57") == ["art57.3"]
    assert refs("en", "pursuant to Article 57 and Schedule-5, Schedule 9") == ["art57", "sch5", "sch9"]
    assert refs("en", "clause (3) or (5)", own="art57.6") == ["art57.3", "art57.5"]
    assert refs("en", "sub-clause (a) of clause (3) of Article 57") == ["art57.3.a"]
    assert refs("en", "sub-clause (a) or (b)", own="art17.2.proviso1.1") == ["art17.2.a", "art17.2.b"]
    assert refs("en", "Part-4") == ["part4"]
    assert refs("en", "Articles 57 and 58") == ["art57", "art58"]
    assert refs("en", "clause (9) of Article 57") == ["?clause (9) of Article 57"]


# --------------------------------------------------------------------------- integration tests

def locate_raw():
    for cand in (os.environ.get("LAWS_LEAN_RAW"), FALLBACK_RAW):
        if cand and (Path(cand) / "constitution-of-nepal-2072").is_dir():
            return Path(cand)
    return None


@pytest.fixture(scope="module")
def raw():
    r = locate_raw()
    if r is None:
        pytest.skip("raw corpus directory not available")
    return r


@pytest.fixture(scope="module")
def out(raw, tmp_path_factory):
    mp = pytest.MonkeyPatch()
    root = tmp_path_factory.mktemp("corpus")
    mp.setattr(common, "CORPUS", root)
    res = k.run(raw)
    first = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    k.run(raw)
    second = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    mp.undo()
    return res, first, second


def by_id(res, lang):
    return {c.id: c for c in res[lang]}


def test_schedule_item_counts(out):
    res = out[0]
    for lang in ("ne", "en"):
        ids = by_id(res, lang)
        for n, want in k.SCHEDULE_ITEMS.items():
            got = [c for c in res[lang] if c.parent == f"sch{n}" and c.level == "item"]
            assert len(got) == want, (lang, n)
            assert f"sch{n}.{want}" in ids and f"sch{n}.{want + 1}" not in ids
        assert all(f"sch{n}" in ids for n in range(1, 10))


def test_article_57_and_pilot_provisions(out):
    res = out[0]
    for lang in ("ne", "en"):
        ids = by_id(res, lang)
        assert all(f"art57.{i}" in ids for i in range(1, 8)) and "art57.8" not in ids
        for a in ("art58", "art59", "art60", "art134", "art136", "preamble", "part5"):
            assert a in ids, (lang, a)
        assert ids["art57.6"].refs == ["art57.3", "art57.5"]
        assert "sch5" in ids["art57.1"].refs
        assert {"art57.1", "art109"} <= set(ids["sch5"].refs)
        assert sum(1 for c in res[lang] if c.level == "article") == 308
        assert sum(1 for c in res[lang] if c.level == "part") == 35


def test_schedule_5_item_9_mentions_taxes(out):
    t = by_id(out[0], "en")["sch5.9"].text.lower()
    assert "income tax" in t and "value-added tax" in t
    assert "मूल्य अभिवृद्धि कर" in by_id(out[0], "ne")["sch5.9"].text


def test_schedule_3_is_empty_image(out):
    for lang in ("ne", "en"):
        s3 = by_id(out[0], lang)["sch3"]
        assert s3.text == "" and "image" in s3.heading


def test_ne_en_id_sets(out):
    res = out[0]
    ne, en = set(by_id(res, "ne")), set(by_id(res, "en"))
    assert not ne - en
    assert en - ne <= {"art182.6.proviso1"}  # English prints this proviso as its own paragraph


def test_source_and_quality(out):
    res = out[0]
    for lang, local in k.SOURCES.items():
        sha = k.register_entry(common.ROOT, local)["sha256"]
        for c in res[lang]:
            assert c.source["file"] == local and c.source["sha256"] == sha
            assert c.version == {"as_of": k.AS_OF}
            assert c.text_quality == "clean"
        assert res[lang][0].id == "preamble"


def test_deterministic_and_valid(out):
    res, first, second = out
    assert first == second and len(first) == 3
    for lang in ("ne", "en"):
        common.check(res[lang])
    lock = next(v for p, v in first.items() if p.name == "constitution.toml").decode()
    assert lock.count("[[document]]") == 2 and 'as_of = "second amendment 2077-03-04 BS"' in lock


def test_sha_mismatch_fails_loudly(raw, tmp_path):
    sub = tmp_path / "constitution-of-nepal-2072"
    sub.mkdir()
    for local in k.SOURCES.values():
        src = raw / local.removeprefix(k.RAW_PREFIX)
        shutil.copy(src, sub / src.name)
    victim = sub / Path(k.SOURCES["ne"]).name
    victim.write_bytes(victim.read_bytes() + b"x")
    with pytest.raises(k.ExtractError, match="sha256 mismatch"):
        k.extract(tmp_path)
