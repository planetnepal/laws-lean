"""Every .rule file under data/rules/np cites a clause that exists in the extracted corpus, and its
quoted text is the clause text at the stated span. The clause text is generated locally from the
raw sources (not published; see .gitignore), so the test is skipped where it has not been built."""

from collections import defaultdict
import json
from pathlib import Path

import pytest

from app.rulespec.validate import load_corpus

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data/corpus/np"
TEXT = [p for p in CORPUS.rglob("*.jsonl") if "align" not in p.parts]


@pytest.mark.skipif(not any("constitution" in p.parts for p in TEXT), reason="clause text not built (python -m app.corpus.constitution)")
def test_every_rule_quotes_its_clause():
    docs = defaultdict(dict)
    for p in TEXT:
        for line in p.read_text(encoding="utf-8").splitlines():
            c = json.loads(line)
            docs[p][c["id"]] = c
    files, _ = load_corpus(ROOT / "data/rules/np")
    assert len(files) > 400
    bad = []
    for f in files:
        s = f.header["source"]
        # the folder is the document id, possibly with a suffix (constitution -> constitution-of-nepal-2072);
        # a document with versions has one file per version (ne.fy2082-83.jsonl)
        cands = [p for p in docs if p.parent.name.startswith(s["document"]) and p.name.split(".")[0] == s["language"]]
        hits = [docs[p][s["clause"]] for p in cands if s["clause"] in docs[p]]
        a, b = s["span"]
        if not any(h.get("text", "")[a:b] == s["text"] for h in hits):
            bad.append((f.header["id"], s["document"], s["clause"], "no such clause" if not hits else "text differs"))
    assert bad == []
