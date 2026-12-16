"""app.corpus.acts: unit tests on inline snippets, integration tests on the real raw PDFs."""

import json
import os
from pathlib import Path

import pytest

from app.corpus import acts, common

NE = """प्रस्तावना : नेपालको संविधानको धारा २९६ को उपधारा (१) बमोजिम यो ऐन बनाएको छ।
परिच्छेद-१
प्रारम्भिक
१. संक्षिप्त नाम : (१) यो ऐनको नाम "परीक्षण ऐन" हो।
(२) यो ऐन तुरुन्त प्रारम्भ हुनेछ।
२. परिभाषा : विषय वा प्रसङ्गले अर्को अर्थ नलागेमा,-
(क) "समिति" भन्नाले दफा ३ बमोजिमको समिति सम्झनु पर्छ।
(ख) "संविधान" भन्नाले नेपालको संविधान सम्झनु पर्छ।
३. समिति : (१) एक समिति रहनेछ :-
(क) अध्यक्ष,
(ख) सदस्य।
(२) उपदफा (१) बमोजिमको समितिले संविधानको धारा ५७ को उपधारा (२) बमोजिम काम गर्नेछ।
तर आवश्यक भए अन्य काम गर्न सक्नेछ।
३क. विशेष समिति : दफा ३ को उपदफा (१) को खण्ड (ख) मा जुनसुकै कुरा लेखिएको भए पनि संविधानको अनुसूची-८
मा उल्लेख भए बमोजिम हुनेछ।
४. ...................
५. अधिकार : (१) स्थानीय तहको अधिकार देहाय बमोजिम हुनेछ :-
क. नगर प्रहरी
(१) गठन र सञ्चालन,
(२) देहायका कार्यमा सहयोग गर्ने :-
(क) सुरक्षा,
(ख) सरसफाई।
ख. सहकारी
(१) दर्ता,
(२) खारेजी।
(२) उपदफा (१) को सर्वसामान्यतामा प्रतिकूल असर नपर्ने।
"""

EN = """Preamble: Whereas, it is expedient to test.
Chapter-1
Preliminary
1. Short Title: (1) This Act may be called the Test Act.
(2) It comes into force at once.
2. Powers: (1) The Local Level shall, subject to Article 57 of the Constitution, exercise:
(a) powers under Schedule-8 of the Constitution; and
(b) powers under clause (a) of sub-section (1) of Section 1.
(2) Notwithstanding sub-section (1), nothing applies; Provided that this holds.
2A. Inserted: Section 105 of the Local Government Operation Act, 2074 is repealed.
3. Last: Done.
"""


def ids(cl):
    return [c.id for c in cl]


def by_id(cl):
    return {c.id: c for c in cl}


def test_ne_structure_and_ids():
    cl = acts.parse_text(NE, "t", "ne")
    common.check(cl)
    got = ids(cl)
    assert got[0] == "preamble"
    for want in ["s1", "s1.1", "s1.2", "s2", "s2.a", "s2.b", "s3", "s3.1", "s3.1.a", "s3.1.b", "s3.2",
                 "s3.2.proviso1", "s3a", "s4", "s5", "s5.1", "s5.1.a", "s5.1.a.1", "s5.1.a.2",
                 "s5.1.a.2.a", "s5.1.a.2.b", "s5.1.b", "s5.1.b.2", "s5.2"]:
        assert want in got, want
    # chapter headings never leak into text
    assert all("परिच्छेद" not in c.text for c in cl)
    assert by_id(cl)["s5.1.a.2.a"].parent == "s5.1.a.2"
    assert by_id(cl)["s3.2.proviso1"].level == "proviso"
    assert by_id(cl)["s3.2"].text.endswith("गर्नेछ।")


def test_ne_repealed_slot_keeps_id():
    c = by_id(acts.parse_text(NE, "t", "ne"))["s4"]
    assert c.text == "" and "repealed" in c.heading


def test_ne_inserted_section_and_subsection_numbers():
    cl = by_id(acts.parse_text(NE, "t", "ne"))
    assert cl["s3a"].number == "3a" and cl["s3a"].heading == "विशेष समिति"


def test_ne_inserted_list_item_is_its_own_clause():
    """(२क) after item (२) is a new item; before the fix its text ran on into item (२)."""
    text = NE.replace("(२) खारेजी।", "(२) खारेजी,\n(२क) नवीकरण,\n(३) अन्य कार्य।")
    cl = by_id(acts.parse_text(text, "t", "ne"))
    assert cl["s5.1.b.2"].text == "खारेजी,"
    assert cl["s5.1.b.2a"].text == "नवीकरण," and cl["s5.1.b.2a"].number == "2a"
    assert cl["s5.1.b.2a"].parent == "s5.1.b"
    assert cl["s5.1.b.3"].text == "अन्य कार्य।"
    assert cl["s5.2"].parent == "s5"


def test_ne_refs():
    cl = by_id(acts.parse_text(NE, "t", "ne"))
    assert cl["preamble"].refs == ["constitution-of-nepal-2072#art296.1"]
    assert cl["s3.2"].refs == ["constitution-of-nepal-2072#art57.2", "s3.1"]
    assert "s3.1.b" in cl["s3a"].refs and "constitution-of-nepal-2072#sch8" in cl["s3a"].refs
    assert cl["s2.a"].refs == ["s3"]


def test_unresolvable_ref_stays_printed():
    text = NE.replace("दफा ३ बमोजिमको", "दफा ९९ बमोजिमको")
    cl = by_id(acts.parse_text(text, "t", "ne"))
    assert cl["s2.a"].refs == ["?दफा ९९"]


def test_reversed_list_markers_are_recovered():
    text = NE.replace("(२) यो ऐन तुरुन्त", ")२( यो ऐन तुरुन्त")
    assert "s1.2" in ids(acts.parse_text(text, "t", "ne"))


def test_mixed_digits_in_section_numbers():
    text = NE.replace("\n२. परिभाषा", "\n2. परिभाषा").replace("\n३. समिति", "\n३= समिति")
    got = ids(acts.parse_text(text, "t", "ne"))
    assert "s2" in got and "s3" in got


def test_garbled_detection_is_per_document():
    # a few stray marker words do not condemn an otherwise clean file
    text = NE.replace("(क) अध्यक्ष,", "(क) ववषय जजल्ला र्नमािण,")
    assert all(c.text_quality == "clean" for c in acts.parse_text(text, "t", "ne"))
    # a broken font mapping shows up as many marker words; then every clause with Devanagari text is flagged
    many = "\n".join(["१. नाम : (१) ववषय जजल्ला र्नमािण"] + ["(%d) ववषय जजल्ला र्नमािण िेरर्भर संववधान" % i for i in range(2, 9)])
    cl = acts.parse_text("प्रस्तावना : ववषय\n" + many, "t", "ne")
    assert by_id(cl)["s1.1"].text_quality == "garbled"


def test_en_structure_and_refs():
    cl = acts.parse_text(EN, "t", "en")
    common.check(cl)
    c = by_id(cl)
    for want in ["preamble", "s1", "s1.1", "s1.2", "s2", "s2.1", "s2.1.a", "s2.1.b", "s2.2",
                 "s2.2.proviso1", "s2a", "s3"]:
        assert want in c, want
    assert c["s2.1"].refs == ["constitution-of-nepal-2072#art57"]
    assert c["s2.1.a"].refs == ["constitution-of-nepal-2072#sch8"]
    assert c["s2.1.b"].refs == ["s1.1.a"] or c["s2.1.b"].refs == ["?clause (a) of sub-section (1) of Section 1"]
    assert c["s2.2"].refs == ["s2.1"]
    assert c["s2a"].refs == ["local-government-operation-act-2074#s105"]


def test_every_clause_has_source_and_version():
    cl = acts.parse_text(NE, "t", "ne", as_of="2081-12-18", file="f.pdf", sha="a" * 64)
    assert all(c.source["file"] == "f.pdf" and c.source["sha256"] == "a" * 64 and c.source["locator"].startswith("p.")
               for c in cl)
    assert all(c.version == {"as_of": "2081-12-18"} for c in cl)


def test_split_pieces():
    main, pieces = acts.split_pieces("काम गर्नेछ। तर अपवाद हुन्छ। स्पष्टीकरण : अर्थ यही हो।", "ne")
    assert main == "काम गर्नेछ।"
    assert [k for k, _ in pieces] == ["proviso", "explanation"]


def test_lid_continues_past_z():
    assert acts.lid(0) == "a" and acts.lid(25) == "z" and acts.lid(26) == "aa"
    for i in range(40):
        assert common.ID_RE.match(f"s1.1.{acts.lid(i)}")


def test_sha_mismatch_fails_loudly(tmp_path):
    for _, _, rel, _ in acts.TARGETS:
        f = tmp_path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"not the registered file")
    with pytest.raises(SystemExit, match="sha256 mismatch"):
        acts.run(tmp_path, corpus=tmp_path / "out")
    assert not (tmp_path / "out").exists()


# ----------------------------------------------------------------------------- integration

def _find_raw() -> Path | None:
    env = os.environ.get("LAWS_LEAN_RAW")
    for cand in (Path(env) if env else None,
                 common.RAW):
        if cand and all((cand / rel).is_file() for _, _, rel, _ in acts.TARGETS):
            return cand
    return None


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    raw = _find_raw()
    if raw is None:
        pytest.skip("raw corpus not available (set LAWS_LEAN_RAW)")
    out = tmp_path_factory.mktemp("corpus")
    acts.run(raw, corpus=out, log=lambda *_: None)
    return raw, out


def load(out, doc, lang):
    return common.read_clauses(out / "acts" / doc / f"{lang}.jsonl")


LGOA = "local-government-operation-act-2074"
COORD = "federal-province-local-coordination-act-2077"


def section_numbers(rows):
    return sorted({int(r["id"][1:].split(".")[0].rstrip("abcdefghijklmnopqrstuvwxyz"))
                   for r in rows if r["level"] == "section"})


@pytest.mark.parametrize("doc,lang,last", [(LGOA, "ne", 121), (COORD, "ne", 35), (COORD, "en", 35)])
def test_sections_contiguous(built, doc, lang, last):
    rows = load(built[1], doc, lang)
    nums = section_numbers(rows)
    assert nums[0] == 1 and nums[-1] == last
    assert [n for n in range(1, last + 1) if n not in nums] == []


def test_lgoa_inserted_sections(built):
    got = {r["id"] for r in load(built[1], LGOA, "ne")}
    assert {"s62a", "s62b", "s116a"} <= got


def test_lgoa_s11_subsections_and_lettered_clauses(built):
    rows = {r["id"]: r for r in load(built[1], LGOA, "ne")}
    for sub in ("s11.1", "s11.2", "s11.3", "s11.4", "s11.5", "s11.6", "s11.7", "s11.8"):
        assert sub in rows, sub
    assert "constitution-of-nepal-2072#sch8" in rows["s11.1"]["refs"]
    letters = [i for i in rows if i.startswith("s11.2.") and i.count(".") == 2]
    assert len(letters) == 22 and letters[0] == "s11.2.a" and letters[-1] == "s11.2.v"
    assert rows["s11.2.a.2.a"]["parent"] == "s11.2.a.2"
    assert rows["s11.2.a.2.l"]["text"]
    assert any(i.startswith("s11.4.") for i in rows)


def test_lgoa_s105_repealed_slot(built):
    rows = {r["id"]: r for r in load(built[1], LGOA, "ne")}
    assert rows["s105"]["text"] == "" and "repealed" in rows["s105"]["heading"]
    assert rows["s64"]["text"] == ""


def test_lgoa_schedules(built):
    rows = {r["id"]: r for r in load(built[1], LGOA, "ne")}
    assert rows["sch1"]["level"] == "schedule" and rows["sch2"]["level"] == "schedule"
    assert "s109" in rows["sch2"]["refs"]
    assert any(i.startswith("sch1.a.") for i in rows)


def test_coordination_s28_3_in_both_languages_and_differences(built):
    ne = {r["id"]: r for r in load(built[1], COORD, "ne")}
    en = {r["id"]: r for r in load(built[1], COORD, "en")}
    assert "s28.3" in ne and "s28.3" in en
    assert "अन्तरप्रदेश" in ne["s28.3"]["text"]                       # reworded by the 2082 amendment
    assert en["s28.3"]["text"].startswith("Chairperson to the Council")  # as enacted
    assert ne["s28.3"]["version"]["as_of"] == "2082-04-14"
    assert en["s28.3"]["version"]["as_of"].startswith("2077-04-13")
    assert ne["s28.3"]["text_quality"] == "garbled" and en["s28.3"]["text_quality"] == "clean"


def test_coordination_s35_points_at_lgoa_s105(built):
    for lang in ("ne", "en"):
        rows = {r["id"]: r for r in load(built[1], COORD, lang)}
        assert f"{LGOA}#s105" in rows["s35.1"]["refs"]


def test_garbled_files_flagged_and_english_clean(built):
    for doc, lang, garbled in [(LGOA, "ne", True), (COORD, "ne", True), (COORD, "en", False)]:
        rows = load(built[1], doc, lang)
        n = sum(r["text_quality"] == "garbled" for r in rows)
        assert (n > len(rows) * 0.9) if garbled else n == 0


def test_source_fields_match_register(built):
    reg = acts.load_register()
    for doc, lang, rel, _ in acts.TARGETS:
        entry = reg[f"data/corpus/np/raw/{rel}"]
        for r in load(built[1], doc, lang):
            assert r["source"]["file"] == f"data/corpus/np/raw/{rel}"
            assert r["source"]["sha256"] == entry["sha256"]
            assert r["doc"] == doc and r["lang"] == lang


def test_common_check_passes(built):
    for doc, lang, _, _ in acts.TARGETS:
        rows = load(built[1], doc, lang)
        common.check([common.Clause(**r) for r in rows])


def test_ne_en_share_ids_apart_from_known_differences(built):
    ne = {r["id"] for r in load(built[1], COORD, "ne")}
    en = {r["id"] for r in load(built[1], COORD, "en")}
    assert {i for i in ne ^ en if not i.startswith("s23.")} <= {"s5.4"}


def test_deterministic(built, tmp_path):
    raw, out = built
    out2 = tmp_path / "again"
    acts.run(raw, corpus=out2, log=lambda *_: None)
    for doc, lang, _, _ in acts.TARGETS:
        a = (out / "acts" / doc / f"{lang}.jsonl").read_bytes()
        b = (out2 / "acts" / doc / f"{lang}.jsonl").read_bytes()
        assert a == b


def test_raw_dir_untouched(built):
    raw = built[0]
    reg = acts.load_register()
    for _, _, rel, _ in acts.TARGETS:
        assert common.sha256_file(raw / rel) == reg[f"data/corpus/np/raw/{rel}"]["sha256"]
