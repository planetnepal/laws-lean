"""app.corpus.fiscal: unit tests on inline snippets, integration tests on the real raw PDFs.

The integration tests are skipped when the raw directory is absent. They look in $LAWS_LEAN_RAW, then in
the main checkout's data/corpus/np/raw. Law Commission and IRD text layers have a broken glyph mapping,
so the figures are asserted on the text exactly as extracted (see the comments next to each assertion).
"""

import os
from collections import deque
from pathlib import Path

import pytest

from app.corpus import common, fiscal
from app.corpus.common import check, read_clauses, write_clauses

DEFAULT_RAW = Path("/Users/lexlapax/projects/planetnepal/laws-lean/data/corpus/np/raw")


def raw_dir() -> Path:
    env = os.environ.get("LAWS_LEAN_RAW")
    for cand in ([Path(env)] if env else []) + [DEFAULT_RAW, common.RAW]:
        if cand.is_dir():
            return cand
    pytest.skip("raw corpus directory not available")


def parse(lines, sections=True, subs=True, after=None):
    p = fiscal.Parser("d", sections=sections, subs=subs)
    p.last_section = after  # (n, "") when the snippet starts at section n + 1
    p.feed(deque((1, ln) for ln in lines))
    return {u.id: u for u in p.units}


def src(**kw):
    base = dict(doc="d", local_path="data/corpus/np/raw/d/x.pdf", sha256="0" * 64, as_of="now", out_name="ne.jsonl")
    base.update(kw)
    return fiscal.Source(**base)


# ------------------------------------------------------------------ units: structure

def test_sections_subsections_clauses_and_inserted_section():
    units = parse([
        "5. एकल कर प्रशासनाः (१) पहिलो उपदफा,–",
        "(क) पहिलो खण्ड,",
        "(ख) दोस्रो खण्ड ।",
        "(२) दोस्रो उपदफा ।",
        "६. अर्को शीर्षक (१) पाठ ।",   # no colon: heading ends at the first "(१)"
        "६क. सवारी साधन कर (१) थपिएको दफा ।",
        "7. सात (१) सात ।",
    ], after=(4, ""))
    assert list(units) == ["s5", "s5.1", "s5.1.a", "s5.1.b", "s5.2", "s6", "s6.1", "s6a", "s6a.1", "s7", "s7.1"]
    assert units["s5"].heading == "एकल कर प्रशासना"  # the "ः" delimiter is dropped, the stray "ा" is kept
    assert units["s6"].heading == "अर्को शीर्षक" and units["s6a"].number == "6a"
    assert units["s5.1.a"].level == "subclause" and units["s5.1"].level == "clause"
    assert units["s5.1.a"].parent.id == "s5.1" and units["s5.1.a"].text == "पहिलो खण्ड,"


def test_stray_markers_are_not_units():
    units = parse([
        "3. शीर्षक (१) पाठ उपदफा",
        "(२) र (३) बमोजजम गरिनेछ ।",     # wrapped reference: "र" follows the number
        "(१) पाठ फेरि ।",                 # wrong sequence: expected (2)
        "(२) दोस्रो उपदफा ।",
    ], after=(2, ""))
    assert list(units) == ["s3", "s3.1", "s3.2"]
    assert "(२) र (३) बमोजजम" in units["s3.1"].text and "(१) पाठ फेरि" in units["s3.1"].text


def test_garbled_clause_letters_and_reversed_brackets():
    units = parse([
        "1. शीर्षक (१) देहाय,–",
        "(क) एक,",
        "(ि) दुई,",          # (ख) rendered "(ि)"
        "(ग) तीन,",
        "(घ) चार,",
        "(ङ) पाँच,",
        "(र्) छ ।",          # (च) rendered "(र्)"
    ])
    assert [i for i in units if i.startswith("s1.1.")] == ["s1.1.a", "s1.1.b", "s1.1.c", "s1.1.d", "s1.1.e", "s1.1.f"]
    assert fiscal.clean_line(")ि( दुई", src()) == "(ि) दुई"


def test_provisos_explanations_and_items():
    units = parse([
        "1. शीर्षक (१) एक ।",
        "(२) दुई ।",
        "(३) मुख्य ।",
        "(क) खण्ड,",
        "तर यो अपवाद हो ।",
        "(ख) अर्को खण्ड,",
        "तर,",
        "(१) पहिलो,",
        "(२) दोस्रो ।",
        "स्पष् टीकरणः व्याख्या यहाँ ।",
        "(४) अर्को ।",
    ])
    assert "s1.3.a.proviso1" in units and units["s1.3.a.proviso1"].level == "proviso"
    assert units["s1.3.a.proviso1"].text == "यो अपवाद हो ।"
    assert units["s1.3.b.proviso1"].text == "" and units["s1.3.b.proviso1.2"].level == "item"
    assert units["s1.3.explanation1"].text == "व्याख्या यहाँ ।" and "s1.4" in units


def test_suffix_subsections_follow_their_number():
    units = parse(["1. क (१) एक ।", "(2) दुई ।", "(4) चार ।"], subs=True)  # (4) skips (3): not accepted
    assert list(units) == ["s1", "s1.1", "s1.2"]
    units = parse(["1. क (१) एक ।", "(२) दुई ।", "(३) तीन ।", "(४) चार ।", "(४क) चार क ।", "(५) पाँच ।"])
    assert [u for u in units if u.startswith("s1.")] == ["s1.1", "s1.2", "s1.3", "s1.4", "s1.4a", "s1.5"]
    units = parse(["1. क (१) एक ।", "(१६) सोह्र ।"])  # not the next number
    assert "s1.16" not in units


def test_table_rows_and_dotted_lines():
    units = parse([
        "1. क (१) मुख्य, तालिका:",
        "(क) १३०० सी.सी.सम्म रु.५,५००।-",   # table row, not clause (क)
        "(२) दुई ।",
        "(३) ..........",
    ])
    assert "s1.1.a" not in units and "रु.५,५००।-" in units["s1.1"].text
    assert list(units) == ["s1", "s1.1", "s1.2", "s1.3"]


def test_footnote_marks_and_digits():
    ird = src(strip_footnote_digits=True)
    assert fiscal.clean_line("424(1) कुनै आय", ird) == "(1) कुनै आय"
    assert fiscal.clean_line("(१४)446", ird) == "(१४)"
    assert fiscal.clean_line("ऐनको 451दफा ४", ird) == "ऐनको दफा ४"
    assert fiscal.clean_line("रु.३,५००।- र 3,500।-", ird) == "रु.३,५००।- र 3,500।-"  # real numbers stay
    assert fiscal.clean_line("सहकारी ऐन, 2074 बमोशजम", ird) == "सहकारी ऐन, 2074 बमोशजम"
    assert fiscal.clean_line("¥(1) text β(16ि)", src()) == "(1) text (16ि)"
    assert fiscal.clean_line("5. एकल", src()) == "5. एकल"


def test_deleted_subsection_keeps_its_id():
    p = fiscal.Parser("d", sections=True)
    p.feed(deque((1, ln) for ln in ["1. क (१) एक ।", "(२) ....", "(३) तीन ।"]))
    clauses = fiscal.finalize(p.units, src(lossy=False))
    by_id = {c.id: c for c in clauses}
    assert by_id["s1.2"].text == "" and by_id["s1.2"].heading == fiscal.DELETED_NOTE
    assert by_id["s1.3"].text == "तीन ।" and [c.seq for c in clauses] == [1, 2, 3, 4]
    check(clauses)


def test_text_quality():
    p = fiscal.Parser("d", sections=True)
    p.feed(deque((1, ln) for ln in ["1. क (१) शब्द ।", "(२) ...."]))
    assert [c.text_quality for c in fiscal.finalize(p.units, src(lossy=True))] == ["garbled", "garbled", "clean"]
    assert {c.text_quality for c in fiscal.finalize(p.units, src(lossy=False))} == {"clean"}


# ------------------------------------------------------------------ units: schedules

def test_schedule_with_groups_and_rows():
    body = [(1, ln) for ln in [
        "(दफा ३ को उपदफा (१) साँग सम्बन्धित)", "कर तथा गैर कर", "(क) कर", "(१) भन्सार,", "(२) अन्तःशुल्क ।", "(ख) गैर कर",
        "(१) राहदानी ।", "(ग) अन्य ।"]]
    units = fiscal.parse_schedule("d", 1, 17, body, sections=False)
    ids = [u.id for u in units]
    assert ids == ["sch1", "sch1.a", "sch1.a.1", "sch1.a.2", "sch1.b", "sch1.b.1", "sch1.c"]
    assert units[0].heading == "कर तथा गैर कर" and units[0].text == "(दफा ३ को उपदफा (१) साँग सम्बन्धित)"
    assert [u.level for u in units] == ["schedule", "clause", "item", "item", "clause", "item", "clause"]


def test_royalty_table_rows_keep_head_and_three_numbers():
    body = [(1, ln) for ln in [
        "(दफा ७ को उपदफा (२) साँग सम्बन्धित)", "रोयल्टीको बाँडफाँट (प्रतिशतमा)", "क्र.सं. शीर्षक सरकार प्रदेश स्थानीय",
        "१ पर्वतारोहण ५० २५ २५", "२ विद्युत ५० २५ २५", "३ पानी तथा अन्य", "प्राकृतिक स्रोत", "५० २५ २५",
        "द्रष्टब्यः-", "(१) पहिलो टिप्पणी", "जारी ।", "(२) दोस्रो टिप्पणी ।"]]
    units = {u.id: u for u in fiscal.parse_schedule(fiscal.IGFA, 4, 20, body, sections=False)}
    assert [u.text for k, u in units.items() if k.startswith("sch4.") and u.level == "item"] == [
        "पर्वतारोहण ५० २५ २५", "विद्युत ५० २५ २५", "पानी तथा अन्य प्राकृतिक स्रोत ५० २५ २५"]
    assert units["sch4"].heading == "रोयल्टीको बाँडफाँट (प्रतिशतमा)" and "क्र.सं." in units["sch4"].text
    assert units["sch4.explanation1"].text == "पहिलो टिप्पणी जारी ।" and units["sch4.explanation2"].level == "explanation"


# ------------------------------------------------------------------ units: references

def refs(text, sec="s6", sub=None):
    return fiscal.extract_refs(text, sec, sub)


def test_refs_within_act():
    assert refs("दफा ६ बमोजजम") == ["s6"]
    assert refs("दफा ५, ६ र ७ सम्वत्") == ["s5", "s6", "s7"]
    assert refs("दफा ५ को उपदफा (१) को खण्ड (क) बमोजजम") == ["s5.1.a"]
    assert refs("दफा ६क बमोजजम") == ["s6a"]
    assert refs("दफा 95क. को उपदफा (6ख), (६ग) बमोजजम") == ["s95a.6b", "s95a.6c"]
    assert refs("उपदफा (१) बमोजजम", sec="s6") == ["s6.1"]
    assert refs("उपदफा (१) र (२) बमोजजम", sec="s6") == ["s6.1", "s6.2"]
    assert refs("उपदफा (२) िा (३) बमोजजम", sec="s3") == ["s3.2", "s3.3"]
    assert refs("उपदफा (१) को खण्ड (ख), (ग) र (घ) बमोजजम", sec="s5") == ["s5.1.b", "s5.1.c", "s5.1.d"]
    assert refs("खण्ड (क) बमोशजम", sec="sch1.1", sub="sch1.1.2") == ["sch1.1.2.a"]
    assert refs("खण्ड (ि) बमोखजम", sec="sch1.1", sub="sch1.1.1") == ["sch1.1.1.b"]      # "(ि)" is (ख)
    assert refs("उपदफा (२)‚ (३)‚ (५) र (७)", sec="sch1.2") == ["sch1.2.2", "sch1.2.3", "sch1.2.5", "sch1.2.7"]
    assert refs("अनुसूर्ी -४ बमोजजम") == ["sch4"] and refs("अनुसूची-४") == ["sch4"] and refs("अनुसूर्ी—१") == ["sch1"]
    assert refs("यस अनुसूचीको दफा १ को उपदफा (१) र उपदफा (४)", sec="sch1.2") == ["sch1.1.1", "sch1.1.4"]
    assert refs("शब्द मात्र") == []


def test_refs_to_the_constitution():
    c = "constitution-of-nepal-2072#"
    assert refs("संविधानको धारा ५९ बमोजजम") == [c + "art59"]
    assert refs("संविधानको धारा ६० को उपधारा (५) बमोजजम") == [c + "art60.5"]
    assert refs("संविधानको धारा २५१ को उपधारा (१) को खण्ड (ग)") == [c + "art251.1.c"]
    assert refs("संविधानको अनुसूची-५ मा") == [c + "sch5"]
    assert refs("संविधानको धारा ५९ र दफा ६") == [c + "art59", "s6"]


def test_unresolvable_refs_keep_their_printed_form():
    assert refs("उपदफा (१) बमोजजम", sec="") == ["?उपदफा (१)"]
    assert refs("दफा (क)ख") == ["?दफा (क)ख"]   # a "दफा" without a number stays as printed
    assert refs("दफा ६ को उपदफा ?") == ["s6"]
    assert fiscal.extract_refs("धारा ६", "s1", None) == ["?धारा ६"]


# ------------------------------------------------------------------ units: sha256 verification

def test_verify_fails_loudly_on_a_hash_mismatch(tmp_path):
    f = tmp_path / "np-igfa-2074" / "lawcommission-np.pdf"
    f.parent.mkdir()
    f.write_bytes(b"not the registered file")
    s = src(local_path="data/corpus/np/raw/np-igfa-2074/lawcommission-np.pdf")
    with pytest.raises(ValueError, match="differs from the register"):
        fiscal.verify(tmp_path, s)
    s.sha256 = common.sha256_file(f)
    assert fiscal.verify(tmp_path, s) == f
    with pytest.raises(FileNotFoundError):
        fiscal.verify(tmp_path / "nowhere", s)


def test_register_lists_the_three_inputs():
    reg = fiscal.load_register()
    for source, _ in fiscal.sources():
        assert reg[source.local_path]["sha256"] == source.sha256


# ------------------------------------------------------------------ integration on the raw files

@pytest.fixture(scope="module")
def extracted():
    raw = raw_dir()
    out = {}
    for source, key in fiscal.sources():
        path = fiscal.verify(raw, source)
        clauses = (fiscal.extract_igfa if key == "igfa" else fiscal.extract_income_tax_schedule1)(path, source)
        out[key] = (source, clauses)
    return out


def by_id(clauses):
    return {c.id: c for c in clauses}


def test_igfa_structure(extracted):
    source, clauses = extracted["igfa"]
    check(clauses)
    ids = by_id(clauses)
    assert clauses[0].id == "preamble"
    sections = [c for c in clauses if c.level == "section"]
    assert [c.number for c in sections] == [str(n) for n in range(1, 7)] + ["6a"] + [str(n) for n in range(7, 40)]
    assert "s6a" in ids and "s6a.2" in ids and "s5.1.d" in ids
    assert [c.id for c in clauses if c.level == "schedule"] == ["sch1", "sch2", "sch3", "sch4"]
    assert {c.source["file"] for c in clauses} == {source.local_path} and {c.source["sha256"] for c in clauses} == {source.sha256}
    assert {c.version["as_of"] for c in clauses} == {"amended up to 2075-11-19 BS"}
    # every within-act reference points at a clause that exists
    for c in clauses:
        for r in c.refs:
            assert r.startswith(("?", fiscal.CONSTITUTION)) or r in ids, (c.id, r)
    assert ids["s7.2"].refs == ["s7.1", "sch4"]
    assert ids["s18.3"].refs == [f"{fiscal.CONSTITUTION}#art60.5"]
    assert {c.text_quality for c in clauses} == {"garbled"}


def test_igfa_vat_split_70_15_15(extracted):
    c = by_id(extracted["igfa"][1])["s6.2"]
    # The Law Commission text layer keeps the numbers as words, not digits: "सत्तरी प्रमतशत" (70%) to the
    # Government of Nepal, "पन्र प्रमतशत" (15%, पन्ध्र with the conjunct dropped by the broken glyph
    # mapping) to the provinces and again to the local levels. No ASCII or Nepali digits are involved.
    assert "सत्तरी प्रमतशत नेपाल सरकारलाई" in c.text
    assert c.text.count("पन्र प्रमतशत") == 2
    assert "पन्र प्रमतशत प्रदेशलाई" in c.text and "पन्र प्रमतशत स्थानीय तहलाई" in c.text
    assert c.refs == ["s6.1"]


def test_igfa_other_splits(extracted):
    ids = by_id(extracted["igfa"][1])
    assert "साठ्ठी प्रमतशत प्रदेश सरकारलाई र र्ालीस प्रमतशत स्थानीय तहलाई" in ids["s6a.2"].text   # 60/40, s.6A(2)
    assert "साठ्ठी प्रमतशत" in ids["s5.2"].text and "र्ालीस प्रमतशत" in ids["s5.2"].text            # 60/40, s.5(2)
    assert ids["s5.2"].refs == ["s5.1.b", "s5.1.c", "s5.1.d"]


def test_igfa_schedule4_has_five_rows_of_50_25_25(extracted):
    ids = by_id(extracted["igfa"][1])
    rows = [ids[f"sch4.{k}"] for k in range(1, 6)]
    assert all(r.level == "item" and r.parent == "sch4" for r in rows)
    # digits survive extraction (Nepali numerals); the head words are garbled ("पिितारोहण" for पर्वतारोहण)
    assert all(r.text.endswith(" ५० २५ २५") for r in rows)
    assert [r.text.rsplit(" ५० २५ २५", 1)[0] for r in rows] == [
        "पिितारोहण", "विद्युत", "िन", "खानी तथा खमनज", "पानी तथा अन्य प्राकृ मतक स्रोत"]
    assert [c.id for c in extracted["igfa"][1] if c.id.startswith("sch4.")][5:] == ["sch4.explanation1", "sch4.explanation2"]
    assert "सम्बजन्धत प्रदेश" in ids["sch4"].text  # the column header travels with the schedule


def test_income_tax_fy2082_83_bands(extracted):
    source, clauses = extracted["ita82"]
    check(clauses)
    ids = by_id(clauses)
    assert {c.version["as_of"] for c in clauses} == {"FY 2082/83 (Finance Act 2082)"}
    assert {c.source["file"] for c in clauses} == {source.local_path}
    assert ids["sch1.1.1.a"].source["locator"] == "p.157" and ids["sch1.1.2"].source["locator"] == "p.158"
    # IRD text keeps the number words ("पााँच लाख", "सात लाख", "दि लाख" = दश, "बीस", "पचास") and the
    # percentage words ("एक", "दि", "बीस", "तीस" + "प्रमतित" for प्रतिशत); the amounts are Rs 5/7/10/20/50 lakh.
    a, b, c, d, e = (ids[f"sch1.1.1.{x}"].text for x in "abcde")
    assert a.startswith("पााँच लाख रुपैयााँसम्म") and a.endswith("एक प्रमतित,")                       # up to 5 lakh: 1%
    assert "पााँच लाख रुपैयााँभन्दा बढी तर सात लाख रुपैयााँसम्म" in b and b.endswith("दि प्रमतित,")  # 5-7 lakh: 10%
    assert "सात लाख रुपैयााँभन्दा बढी तर दि लाख रुपैयााँसम्म" in c and c.endswith("बीस प्रमतित,")   # 7-10 lakh: 20%
    assert "दि लाख रुपैयााँभन्दा बढी तर बीस लाख रुपैयााँसम्म" in d and "तीस प्रमतित" in d            # 10-20 lakh: 30%
    assert e.startswith("बीस लाख रुपैयााँभन्दा बढी पचास लाख रुपैयााँसम्म")                              # 20-50 lakh
    assert "थप बीस प्रमतित" in e and "पचास लाख रुपैयााँभन्दा बढी" in e and "थप तीस प्रमतित" in e   # +20% / +30% above 50
    assert ids["sch1.1.1.a.proviso1"].level == "proviso"
    assert ids["sch1.1.2.a"].text.startswith("छ लाख")  # couple schedule s.1(2): 6 lakh first band
    assert ids["sch1.1.1"].refs == ["sch1.1.2", "sch1.1.4", "sch1.1.4a"]
    assert ids["sch1.1.9"].text == "" and ids["sch1.1.9"].heading == fiscal.DELETED_NOTE
    assert "रु.५,५००।-" in ids["sch1.1.13"].text and "(१) कार" in ids["sch1.1.13"].text


def test_income_tax_fy2083_84_bands(extracted):
    source, clauses = extracted["ita83"]
    check(clauses)
    ids = by_id(clauses)
    assert {c.version["as_of"] for c in clauses} == {"FY 2083/84 (Finance Act 2083)"}
    assert ids["sch1.1.1.a"].source["locator"] == "p.150"
    # Law Commission text: "दश लाि" (दश लाख), "पन्त्र" (पन्ध्र), "पखच्चस" (पच्चीस), "चामलस" (चालीस), "मबस"
    # (बीस), "सत्ताईस", "प्रमिशि" (प्रतिशत). Amounts are Rs 10/15/25/40 lakh; rates 1/10/20/27%, then +2 points.
    a, b, c, d, e = (ids[f"sch1.1.1.{x}"].text for x in "abcde")
    assert a.startswith("दश लाि रुपैयााँसम्म") and a.endswith("एक प्रमिशि,")                              # up to 10 lakh: 1%
    assert "दश लाि रुपैयााँभन्त्दा बढी िर पन्त्र लाि रुपैयााँसम्म" in b and b.endswith("दश प्रमिशि,")    # 10-15 lakh: 10%
    assert "पन्त्र लाि रुपैयााँभन्त्दा बढी िर पखच्चस लाि रुपैयााँसम्म" in c and c.endswith("मबस प्रमिशि,")  # 15-25 lakh: 20%
    assert d.startswith("पखच्चस लाि रुपैयााँभन्त्दा बढी करयोग्य आय") and "सत्ताईस प्रमिशि" in d         # above 25 lakh: 27%
    assert e.startswith("चामलस लाि रुपैयााँभन्त्दा बढी") and "थप दुई प्रमिशि ववन्त्दुले" in e           # above 40 lakh: +2 points
    # s.1(2), the couple schedule, is deleted: the ID is kept, empty, with a heading note
    assert ids["sch1.1.2"].text == "" and ids["sch1.1.2"].heading == fiscal.DELETED_NOTE
    assert "sch1.1.2.a" not in ids
    # the word "खण्ड" is garbled to "िण्ड" in this file, so "िण्ड (क) बमोखजम" is not recognised as a reference
    assert ids["sch1.1.1.b"].refs == []


def test_garbled_flags_on_integration_data(extracted):
    for key in ("ita82", "ita83"):
        for c in extracted[key][1]:
            if c.text == "" and not fiscal.DEVANAGARI_LETTER.search(c.heading or ""):
                assert c.text_quality == "clean"
            else:
                assert c.text_quality == "garbled"


def test_output_is_deterministic_and_matches_committed_files(extracted, tmp_path):
    for key, (source, clauses) in extracted.items():
        a = write_clauses(tmp_path / "a" / source.out_name, clauses)
        b = write_clauses(tmp_path / "b" / source.out_name, clauses)
        assert a == b and (tmp_path / "a" / source.out_name).read_bytes() == (tmp_path / "b" / source.out_name).read_bytes()
        committed = common.CORPUS / "acts" / source.doc / source.out_name
        if committed.exists():
            assert committed.read_bytes() == (tmp_path / "a" / source.out_name).read_bytes()
        assert read_clauses(tmp_path / "a" / source.out_name)[0]["seq"] == 1


def test_cli_writes_outputs_and_lock_fragment(tmp_path):
    raw = raw_dir()
    saved = common.CORPUS
    try:
        assert fiscal.main(["--raw", str(raw), "--out", str(tmp_path)]) == 0
        first = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
        assert fiscal.main(["--raw", str(raw), "--out", str(tmp_path)]) == 0
        assert first == {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    finally:
        common.CORPUS = saved
    assert (tmp_path / "lock.d/fiscal.toml").read_text(encoding="utf-8").count("[[document]]") == 3
    assert (tmp_path / "acts/np-igfa-2074/ne.jsonl").is_file()
    assert (tmp_path / "acts/np-income-tax-act-2058/ne.fy2082-83.jsonl").is_file()
    assert (tmp_path / "acts/np-income-tax-act-2058/ne.fy2083-84.jsonl").is_file()
