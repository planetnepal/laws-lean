from app.corpus import graph
from app.corpus.common import Clause, write_clauses


def cl(id, seq, refs=(), parent=None, level="section"):
    return Clause(id=id, seq=seq, doc="d", lang="ne", level=level, parent=parent, number=None, heading=None,
                  text="t", source={"file": "f", "sha256": "x", "locator": "p.1"}, version={"as_of": "now"},
                  refs=list(refs))


def test_kinds_anchors_and_cycles(tmp_path):
    rows = [cl("s1", 1, ["s2"]), cl("s2", 2, ["s1"]), cl("s3", 3, ["sch1", "s9", "?उपदफा (४)", "other#art1"]),
            cl("sch1", 4, ["s3"], level="schedule")]
    write_clauses(tmp_path / "d/ne.jsonl", rows)
    entries = [{"doc": "d", "lang": "ne", "path": "d/ne.jsonl"}]
    r = graph.build(entries, tmp_path)
    assert r["cycles"] == [["d/ne.jsonl#s1", "d/ne.jsonl#s2"]]      # s3<->sch1 is an anchor, not a cycle
    assert r["anchors"] == 1
    assert [d["ref"] for d in r["dangling"]] == ["s9"]
    assert [u["ref"] for u in r["unresolved"]] == ["?उपदफा (४)"]
    assert [o["ref"] for o in r["out_of_scope"]] == ["other#art1"]
