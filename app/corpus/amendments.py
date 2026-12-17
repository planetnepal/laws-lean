"""Phase 3: Amendment tracking, version diffing, and corpus-scale encoding coverage (laws-lean-uks.1).

Operates strictly on pinned metadata (`data/corpus/np/corpus.lock`, `data/versions/sources.d/*.toml`),
clause IDs / hashes (never redistributing whole raw documents), and `.rule` files under `data/rules/np/`.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import tomllib

from app.rulespec.validate import load_corpus

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / "data/corpus/np/corpus.lock"
RULES = ROOT / "data/rules/np"
VOCAB = ROOT / "app/translate/vocab.toml"


def _load_lock(lock_path: Path = LOCK) -> list[dict]:
    return tomllib.loads(lock_path.read_text(encoding="utf-8"))["document"]


def _load_clause_hashes(path: Path) -> dict[str, str]:
    """Return {clause_id: sha256(normalised_or_raw_text)} without exporting full source text."""
    if not path.is_file():
        return {}
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        txt = row.get("text_normalised") or row.get("text") or ""
        out[row["id"]] = hashlib.sha256(txt.encode("utf-8")).hexdigest()[:16]
    return out


def _rule_facts_by_clause(files: list, doc_slug: str, tag: str | None = None) -> dict[str, set[str]]:
    out: dict[str, set[str]] = defaultdict(set)
    for rf in files:
        s = rf.header.get("source", {})
        doc = s.get("document", "")
        if not (doc_slug == doc or doc_slug.startswith(doc)):
            continue
        if tag and rf.path and tag not in str(rf.path):
            continue
        cid = s.get("clause", "")
        for r in rf.rules:
            out[cid].add(str(r.head))
    return dict(out)


def _version_tag(path_str: str) -> str | None:
    name = Path(path_str).name  # e.g. ne.fy2082-83.jsonl
    parts = name.split(".")
    return parts[1] if len(parts) >= 3 else None


def diff_version_pair(old_entry: dict, new_entry: dict, files: list, *, root: Path = ROOT) -> dict:
    """Diff two pinned versions of the same document at clause-hash and rule-fact level."""
    old_h = _load_clause_hashes(root / old_entry["path"])
    new_h = _load_clause_hashes(root / new_entry["path"])

    old_ids, new_ids = set(old_h), set(new_h)
    added = sorted(new_ids - old_ids)
    removed = sorted(old_ids - new_ids)
    changed = sorted(cid for cid in (old_ids & new_ids) if old_h[cid] != new_h[cid])

    old_tag = _version_tag(old_entry["path"])
    new_tag = _version_tag(new_entry["path"])
    old_facts = _rule_facts_by_clause(files, old_entry["doc"], old_tag)
    new_facts = _rule_facts_by_clause(files, new_entry["doc"], new_tag)

    rule_diffs = []
    for cid in sorted(set(old_facts) | set(new_facts)):
        a, b = old_facts.get(cid, set()), new_facts.get(cid, set())
        if a != b:
            rule_diffs.append({
                "clause": cid,
                "removed_facts": sorted(a - b),
                "added_facts": sorted(b - a),
            })

    return {
        "doc": old_entry["doc"],
        "lang": old_entry["lang"],
        "from_version": old_entry.get("as_of", old_tag or "old"),
        "to_version": new_entry.get("as_of", new_tag or "new"),
        "from_clauses": old_entry["clauses"],
        "to_clauses": new_entry["clauses"],
        "clauses_added": added,
        "clauses_removed": removed,
        "clauses_changed": changed,
        "rule_diffs": rule_diffs,
    }


def analyze_corpus_scale(
    *,
    lock_path: Path = LOCK,
    rules_dir: Path = RULES,
    vocab_path: Path = VOCAB,
    root: Path = ROOT,
) -> dict:
    """Compute amendment diffs, translation-version lags, and per-document encoding coverage."""
    entries = _load_lock(lock_path)
    files, _ = load_corpus(rules_dir)
    vocab = tomllib.loads(vocab_path.read_text(encoding="utf-8")).get("slice", {}) if vocab_path.exists() else {}

    # 1. Version diffs for any (doc, lang) with multiple pinned entries
    by_doc_lang: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for e in entries:
        by_doc_lang[(e["doc"], e["lang"])].append(e)

    version_diffs = []
    for (doc, lang), group in sorted(by_doc_lang.items()):
        if len(group) >= 2:
            ordered = sorted(group, key=lambda x: x["path"])
            for a, b in zip(ordered, ordered[1:]):
                version_diffs.append(diff_version_pair(a, b, files, root=root))

    # 2. Translation lag where ne and en have different `as_of` dates
    by_doc: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for e in entries:
        by_doc[e["doc"]][e["lang"]].append(e)

    translation_lags = []
    for doc, langs in sorted(by_doc.items()):
        if "ne" in langs and "en" in langs:
            ne_as_of = langs["ne"][-1].get("as_of", "")
            en_as_of = langs["en"][-1].get("as_of", "")
            if ne_as_of != en_as_of:
                translation_lags.append({
                    "doc": doc,
                    "ne_as_of": ne_as_of,
                    "en_as_of": en_as_of,
                })

    # 3. Per-document encoding coverage across authoritative Nepali corpus entries
    slices_by_corpus: dict[str, list[str]] = defaultdict(list)
    for sname, sdef in vocab.items():
        slices_by_corpus[sdef.get("corpus", "")].append(sname)

    coverage = []
    for e in entries:
        if e["lang"] != "ne":
            continue
        tag = _version_tag(e["path"])
        matched = []
        for rf in files:
            s = rf.header.get("source", {})
            doc = s.get("document", "")
            if not (e["doc"] == doc or e["doc"].startswith(doc)):
                continue
            if tag and rf.path and tag not in str(rf.path):
                continue
            matched.append(rf)
        st_counts = Counter(rf.status for rf in matched)
        covered_clauses = {rf.header.get("source", {}).get("clause", "") for rf in matched if rf.header.get("source", {}).get("clause")}
        rel_corpus = e["path"].removeprefix("data/corpus/np/")
        total_cl = e["clauses"]
        coverage.append({
            "doc": e["doc"],
            "as_of": e.get("as_of", ""),
            "total_clauses": total_cl,
            "encoded_clauses": len(covered_clauses),
            "coverage_pct": round(100.0 * len(covered_clauses) / total_cl, 1) if total_cl else 0.0,
            "rule_files": len(matched),
            "formal": st_counts.get("formal", 0),
            "llm_suggested": st_counts.get("llm-suggested", 0),
            "draft": st_counts.get("draft", 0),
            "dismissed": st_counts.get("dismissed", 0),
            "drafting_slices": sorted(slices_by_corpus.get(rel_corpus, [])),
        })

    return {
        "coverage": coverage,
        "version_diffs": version_diffs,
        "translation_lags": translation_lags,
    }
