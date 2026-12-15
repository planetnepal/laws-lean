import pytest

from app.corpus.common import Clause, check, letter_id, ascii_digits, write_clauses, read_clauses


def c(id, seq, parent=None, level="article"):
    return Clause(id=id, seq=seq, doc="d", lang="ne", level=level, parent=parent, number=None, heading=None,
                  text="t", source={"file": "f", "sha256": "x", "locator": "p.1"}, version={"as_of": "now"})


def test_letters_and_digits():
    assert [letter_id(x) for x in "कखगघङ"] == list("abcde")
    assert letter_id("(ख)") == "b" and letter_id("(c)") == "c"
    assert letter_id("ब") == "w" and letter_id("भ") == "x"
    assert letter_id("य") == "z" and letter_id("र") == "aa" and letter_id("ज्ञ") == "aj"
    check([c("s11", 1), c(f"s11.{letter_id('ज्ञ')}", 2, "s11", "clause")])
    assert ascii_digits("धारा ५७(१)") == "धारा 57(1)"


def test_check_rejects_bad_records():
    check([c("art57", 1), c("art57.1", 2, "art57", "clause")])
    for bad in ([c("Art57", 1)], [c("art57", 1), c("art57", 2)], [c("art57.1", 1, "art57", "clause")],
                [c("art57", 2)]):
        with pytest.raises(ValueError):
            check(bad)


def test_write_is_deterministic(tmp_path):
    rows = [c("sch5", 1, level="schedule"), c("sch5.9", 2, "sch5", "item"), c("s6a.2.proviso1", 3, None, "proviso")]
    a = write_clauses(tmp_path / "a.jsonl", rows)
    b = write_clauses(tmp_path / "b.jsonl", rows)
    assert a == b and read_clauses(tmp_path / "a.jsonl")[1]["id"] == "sch5.9"
