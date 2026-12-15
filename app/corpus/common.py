"""Shared helpers for the clause extractors. The format is specified in FORMAT.md."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data/corpus/np"
RAW = CORPUS / "raw"

NEPALI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
# Devanagari consonants in dictionary order, then the conjunct letters used in long lists;
# official English lettering follows this order.
CONSONANTS = "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह"
LETTERS = list(CONSONANTS) + ["क्ष", "त्र", "ज्ञ"]
LEVELS = {"part", "article", "section", "clause", "subclause", "item", "schedule", "proviso",
          "explanation", "preamble"}
ID_RE = re.compile(r"^(preamble|part\d+|(art|s|sch)\d+[a-z]?(\.(\d+[a-z]?|[a-z]{1,2}|proviso\d+|explanation\d+))*)$")


def ascii_digits(s: str) -> str:
    return s.translate(NEPALI_DIGITS)


def letter_id(ch: str) -> str:
    """Map a Nepali clause letter (क, ख, …) or a Latin one to the Latin ID letter."""
    ch = ch.strip("()")
    if ch.isascii():
        return ch.lower()
    i = LETTERS.index(ch)
    abc = "abcdefghijklmnopqrstuvwxyz"
    return abc[i] if i < 26 else "a" + abc[i - 26]  # …y, z, aa, ab … within ID_RE


def norm_space(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class Clause:
    id: str
    seq: int
    doc: str
    lang: str
    level: str
    parent: str | None
    number: str | None
    heading: str | None
    text: str
    source: dict
    version: dict
    refs: list[str] = field(default_factory=list)
    text_quality: str = "clean"
    text_normalised: str | None = None   # machine-repaired reading of garbled text; never authoritative
    normalised_by: str | None = None     # e.g. "app.corpus.repair@1"; written only when set


def check(clauses: list[Clause]) -> None:
    """Raise ValueError on any violation of FORMAT.md that can be checked locally."""
    seen: set[str] = set()
    for i, c in enumerate(clauses, 1):
        if c.seq != i:
            raise ValueError(f"{c.id}: seq {c.seq}, expected {i}")
        if not ID_RE.match(c.id):
            raise ValueError(f"bad id {c.id!r}")
        if c.id in seen:
            raise ValueError(f"duplicate id {c.id!r}")
        seen.add(c.id)
        if c.level not in LEVELS:
            raise ValueError(f"{c.id}: bad level {c.level!r}")
        if c.parent is not None and c.parent not in seen:
            raise ValueError(f"{c.id}: parent {c.parent!r} not seen before it")
        if c.text_quality not in ("clean", "garbled"):
            raise ValueError(f"{c.id}: bad text_quality")
        if (c.text_normalised is None) != (c.normalised_by is None):
            raise ValueError(f"{c.id}: text_normalised and normalised_by must be set together")
        if c.text_normalised is not None and c.text_quality != "garbled":
            raise ValueError(f"{c.id}: text_normalised only for garbled text")
        if not {"file", "sha256", "locator"} <= set(c.source):
            raise ValueError(f"{c.id}: incomplete source")


def write_clauses(path: Path, clauses: list[Clause]) -> str:
    """Validate and write clauses deterministically; return the output's sha256."""
    check(clauses)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for c in clauses:
        d = asdict(c)
        d["refs"] = sorted(set(d["refs"]))
        if d["normalised_by"] is None:
            del d["normalised_by"]
        lines.append(json.dumps(d, ensure_ascii=False, sort_keys=True))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return sha256_file(path)


def read_clauses(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def write_lock_fragment(extractor: str, documents: list[dict]) -> Path:
    """documents: dicts with doc, lang, path, clauses, sha256, raw_file, raw_sha256, as_of."""
    out = CORPUS / "lock.d" / f"{extractor}.toml"
    out.parent.mkdir(parents=True, exist_ok=True)
    keys = ("doc", "lang", "path", "clauses", "sha256", "raw_file", "raw_sha256", "as_of")
    parts = [f"# Written by app.corpus.{extractor}; do not edit by hand.\n"]
    for d in sorted(documents, key=lambda d: (d["doc"], d["lang"])):
        parts.append("[[document]]")
        for k in keys:
            v = d[k]
            parts.append(f"{k} = {v}" if isinstance(v, int) else f"{k} = {json.dumps(str(v), ensure_ascii=False)}")
        parts.append(f'extractor = "app.corpus.{extractor}"\n')
    out.write_text("\n".join(parts), encoding="utf-8")
    return out
