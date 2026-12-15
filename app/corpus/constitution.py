"""Clause extractor for the Constitution of Nepal 2072 BS (as amended up to the second amendment).

Inputs (registered in data/versions/sources.d/constitution.toml, read as data only):
- Nepali, authoritative: the MoLJPA consolidated DOCX (parsed with zipfile + xml.etree);
- English, reference: the Law Commission translation PDF (parsed with pypdf).

Output (see FORMAT.md): data/corpus/np/constitution/constitution-of-nepal-2072/{ne,en}.jsonl and
data/corpus/np/lock.d/constitution.toml.

Run: python -m app.corpus.constitution [--raw DIR]
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path

from . import common
from .common import Clause, ascii_digits, letter_id, norm_space, sha256_file, write_clauses, write_lock_fragment

EXTRACTOR = "constitution"
KIND = "constitution"
DOC = "constitution-of-nepal-2072"
AS_OF = "second amendment 2077-03-04 BS"
RAW_PREFIX = "data/corpus/np/raw/"
SOURCES = {
    "ne": "data/corpus/np/raw/constitution-of-nepal-2072/ne-moljpa-consolidated-2nd-amendment.docx",
    "en": "data/corpus/np/raw/constitution-of-nepal-2072/en-lawcommission-2nd-amendment.pdf",
}
REGISTER = "data/versions/sources.d/constitution.toml"
N_ARTICLES = 308
N_PARTS = 35
SCHEDULE_ITEMS = {5: 35, 6: 21, 7: 25, 8: 22, 9: 15}  # per the fetch report
SCH3_NOTE = "[image in the source; text not extracted]"

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DEV = "ऀ-ॿ"

Line = tuple[str, str]  # (text, locator)


class ExtractError(RuntimeError):
    pass


# --------------------------------------------------------------------------- language profiles

@dataclass(frozen=True)
class Lang:
    code: str
    part_re: re.Pattern
    num_marker: re.Pattern
    let_marker: re.Pattern
    prov_re: re.Pattern
    bare_prov_re: re.Pattern
    expl_re: re.Pattern
    note_re: re.Pattern
    sch_header_re: re.Pattern

    def letter_index(self, ch: str) -> int | None:
        if self.code == "ne":
            i = common.CONSONANTS.find(ch)
            return i if i >= 0 else None
        return ord(ch) - 97 if len(ch) == 1 and "a" <= ch <= "z" else None

    def to_int(self, s: str) -> int:
        return int(ascii_digits(s))


NE = Lang(
    "ne",
    part_re=re.compile(r"^भाग\s*[–-]\s*([०-९]+)\s*$"),
    num_marker=re.compile(r"^\(?([०-९]+)\)\s*(.*)$"),
    let_marker=re.compile(r"^\(?([क-ह])\)\s*(.*)$"),
    prov_re=re.compile(r"^तर(?=[\s,]|$)"),
    bare_prov_re=re.compile(r"^तर\s*,?\s*$"),
    expl_re=re.compile(r"^स्पष्टीकरण\s*ः"),
    note_re=re.compile(r"^द्रष्टव्य\s*ः"),
    sch_header_re=re.compile(r"^अनुसूची\s*[–-]\s*([०-९]+)\s*$"),
)
EN = Lang(
    "en",
    part_re=re.compile(r"^Part-(\d+)\s*$"),
    num_marker=re.compile(r"^\(?(\d+)\)\s*(.*)$"),
    let_marker=re.compile(r"^\(?([a-z])\)\s*(.*)$"),
    prov_re=re.compile(r"^Provided\b"),
    bare_prov_re=re.compile(r"^Provided that\s*:?\s*$"),
    expl_re=re.compile(r"^Explanation\s*:"),
    note_re=re.compile(r"^Note\s*:"),
    sch_header_re=re.compile(r"^Schedule-(\d+)\s*$"),
)
NE_ART_RE = re.compile(r"^([०-९]+)\s*[.।]?\s*([^ः]+?)\s*ः\s*(.*)$")


# --------------------------------------------------------------------------- builder

class Builder:
    """Accumulates clauses in document order; text is assembled from fragments at the end."""

    def __init__(self, lang: Lang, file: str, sha: str, quality_check) -> None:
        self.lang = lang
        self.file = file
        self.sha = sha
        self.clauses: list[Clause] = []
        self.byid: dict[str, Clause] = {}
        self.frags: dict[str, list[str]] = {}
        self.warnings: list[str] = []
        self.counts: dict[tuple[str, str], int] = {}
        self.quality_check = quality_check

    def add(self, id: str, level: str, parent: str | None, number: str | None, heading: str | None,
            text: str, locator: str) -> Clause:
        c = Clause(id=id, seq=len(self.clauses) + 1, doc=DOC, lang=self.lang.code, level=level, parent=parent,
                   number=number, heading=heading, text="",
                   source={"file": self.file, "sha256": self.sha, "locator": locator},
                   version={"as_of": AS_OF})
        self.clauses.append(c)
        self.byid[id] = c
        self.frags[id] = [text] if text else []
        return c

    def append(self, c: Clause, text: str) -> None:
        self.frags[c.id].append(text)

    def next_special(self, parent: Clause, kind: str) -> int:
        key = (parent.id, kind)
        self.counts[key] = self.counts.get(key, 0) + 1
        return self.counts[key]

    def finish(self) -> list[Clause]:
        for c in self.clauses:
            c.text = join_frags(self.frags[c.id], self.lang.code == "en")
            c.text_quality = "garbled" if self.quality_check(c.text) or self.quality_check(c.heading or "") else "clean"
        return self.clauses


def join_frags(frags: list[str], hyphen_join: bool) -> str:
    out = ""
    for f in frags:
        f = norm_space(f)
        if not f:
            continue
        if not out:
            out = f
        elif hyphen_join and out[-1] == "-" and len(out) > 1 and out[-2].isalpha() and f[0].isalnum():
            out += f  # a compound broken across lines: "caste-" + "based"
        else:
            out += " " + f
    return out


# an English line that ends mid-reference ("... sub-clause", "... of"): the next line continues it
WRAPPED_REF_RE = re.compile(r"(?:sub-clauses?|clauses?|Articles?|\bof|\bto)\s*$")


def lossy_text(s: str) -> bool:
    """True when a string shows signs of a broken text layer."""
    return bool(re.search("[�-]|\\(cid:", s))


# --------------------------------------------------------------------------- body parser

def find_article(lang: Lang, lines: list[Line], i: int, expected: int) -> tuple[int, str, str, int] | None:
    """If lines[i] opens article `expected`, return (number, heading, rest, last line index consumed)."""
    s = lines[i][0]
    if lang.code == "ne":
        m = NE_ART_RE.match(s)
        if m and lang.to_int(m.group(1)) == expected and not s.startswith("("):
            return expected, norm_space(m.group(2)), m.group(3), i
        return None
    m = re.match(r"^(\d+)\.\s*(.*)$", s)
    if not m or int(m.group(1)) != expected:
        return None
    buf, j = m.group(2), i
    if ":" not in buf:
        # a heading printed without its colon (Art. 242): split at the first clause marker
        mm = re.match(r"^(.*?)\s+(\(1\).*)$", buf)
        if mm:
            return expected, norm_space(mm.group(1)), mm.group(2), i
    while ":" not in buf and j - i < 3 and j + 1 < len(lines) and not lines[j + 1][0].startswith("("):
        j += 1
        buf += " " + lines[j][0]
    if ":" not in buf:
        return None
    head, _, rest = buf.partition(":")
    return expected, norm_space(head), rest, j


def parse_body(b: Builder, lines: list[Line]) -> None:
    lang = b.lang
    lines = [(s.strip(), loc) for s, loc in lines if s.strip()]
    pre_head = "प्रस्तावना" if lang.code == "ne" else "Preamble:"
    start = next((k for k, (s, _) in enumerate(lines) if s.strip() == pre_head), None)
    if start is None:
        raise ExtractError("preamble heading not found")
    i = start + 1
    pre = None
    part: Clause | None = None
    expected_art, expected_part = 1, 1
    art: Clause | None = None
    last: Clause | None = None
    # per-article state
    clause: Clause | None = None
    clause_n = 0
    sub_idx = -1
    top_letter: Clause | None = None
    top_idx = -1
    top_sub_n = 0
    prov_list: Clause | None = None
    prov_last = 0

    def reset_article() -> None:
        nonlocal clause, clause_n, sub_idx, top_letter, top_idx, top_sub_n, prov_list, prov_last
        clause, clause_n, sub_idx = None, 0, -1
        top_letter, top_idx, top_sub_n = None, -1, 0
        prov_list, prov_last = None, 0

    pending: tuple[str, str] | None = None  # text to process again (rest of an article line)
    while i < len(lines) or pending:
        if pending:
            s, loc = pending
            pending = None
            i_adv = False
        else:
            s, loc = lines[i]
            i_adv = True
        s = s.strip()
        if not s:
            i += 1 if i_adv else 0
            continue
        if i_adv:
            # part heading
            m = lang.part_re.match(s)
            if m and lang.to_int(m.group(1)) == expected_part:
                n = expected_part
                expected_part += 1
                j = i + 1
                title: list[str] = []
                while j < len(lines) and find_article(lang, lines, j, expected_art) is None:
                    if lines[j][0].strip():
                        title.append(lines[j][0].strip())
                    j += 1
                part = b.add(f"part{n}", "part", None, str(n), norm_space(" ".join(title)), "", loc)
                art = None
                last = part
                reset_article()
                i = j
                continue
            if part is None:  # preamble text
                if pre is None:
                    pre = b.add("preamble", "preamble", None, None, None, "", loc)
                b.append(pre, s)
                i += 1
                continue
            fa = find_article(lang, lines, i, expected_art)
            if fa is not None:
                n, heading, rest, j = fa
                expected_art += 1
                art = b.add(f"art{n}", "article", part.id, str(n), heading, "", loc)
                last = art
                reset_article()
                i = j + 1
                if rest.strip():
                    pending = (rest, loc)
                continue
            i += 1
        if art is None:
            # text between a part heading and its first article (should not occur)
            b.warnings.append(f"{loc}: text outside article: {s[:40]!r}")
            continue

        # -------- markers
        mp = lang.prov_re.match(s)
        me = lang.expl_re.match(s)
        mn = lang.num_marker.match(s)
        ml = lang.let_marker.match(s)
        if lang.code == "en" and last is not None and b.frags[last.id] and WRAPPED_REF_RE.search(b.frags[last.id][-1]):
            mn = ml = None  # the line starts "(a) of clause (1)...": a reference wrapped across lines, not a marker

        if mp or me:
            kind = "proviso" if mp else "explanation"
            if clause is not None:
                parent = clause
            elif top_letter is not None:
                parent = top_letter
            else:
                parent = art
            k = b.next_special(parent, kind)
            c = b.add(f"{parent.id}.{kind}{k}", kind, parent.id, None, None, s, loc)
            last = c
            prov_list, prov_last = (c, 0) if (mp and lang.bare_prov_re.match(s)) else (None, 0)
            continue

        if mn:
            n = lang.to_int(mn.group(1))
            rest = mn.group(2)
            if prov_list is not None and n == prov_last + 1:
                c = b.add(f"{prov_list.id}.{n}", "item", prov_list.id, str(n), None, rest, loc)
                prov_last = n
                last = c
                continue
            if top_letter is not None and clause is None and n == top_sub_n + 1:
                c = b.add(f"{top_letter.id}.{n}", "subclause", top_letter.id, str(n), None, rest, loc)
                top_sub_n = n
                last = c
                continue
            if n == clause_n + 1:
                clause = b.add(f"{art.id}.{n}", "clause", art.id, str(n), None, rest, loc)
                clause_n, sub_idx, prov_list = n, -1, None
                top_letter, top_idx, top_sub_n = None, -1, 0
                last = clause
                continue
            b.warnings.append(f"{loc}: numbered marker ({n}) out of sequence in {art.id}; kept as text")
        elif ml:
            idx = lang.letter_index(ml.group(1))
            rest = ml.group(2)
            letter = letter_id(ml.group(1))
            if idx is not None:
                if clause is not None and idx == sub_idx + 1:
                    c = b.add(f"{clause.id}.{letter}", "subclause", clause.id, letter, None, rest, loc)
                    sub_idx, prov_list = idx, None
                    last = c
                    continue
                if clause is None and idx == top_idx + 1:
                    top_letter = b.add(f"{art.id}.{letter}", "clause", art.id, letter, None, rest, loc)
                    top_idx, top_sub_n, prov_list = idx, 0, None
                    last = top_letter
                    continue
            b.warnings.append(f"{loc}: lettered marker ({ml.group(1)}) out of sequence in {art.id}; kept as text")
        # continuation of the previous unit
        if last is None:
            raise ExtractError(f"{loc}: text with nothing to continue: {s[:60]!r}")
        b.append(last, s)



def check_body_counts(b: Builder) -> None:
    for level, want in (("article", N_ARTICLES), ("part", N_PARTS)):
        got = sum(1 for c in b.clauses if c.level == level)
        if got != want:
            raise ExtractError(f"{b.lang.code}: found {got} {level}s, expected {want}")


# --------------------------------------------------------------------------- schedules

def sch_header(b: Builder, n: int, relating: str, title: str, loc: str, image: bool = False) -> Clause:
    if image:
        heading = norm_space(f"{title} {relating} {SCH3_NOTE}")
        return b.add(f"sch{n}", "schedule", None, str(n), heading, "", loc)
    return b.add(f"sch{n}", "schedule", None, str(n), norm_space(title), relating, loc)


def add_special(b: Builder, sch: Clause, kind: str, s: str, loc: str) -> Clause:
    k = b.next_special(sch, kind)
    return b.add(f"{sch.id}.{kind}{k}", kind, sch.id, None, None, s, loc)


def schedule_list_items(b: Builder, sch: Clause, body: list[Line], groups: bool) -> None:
    """Numbered paragraphs (schedule 1); lettered lines are group headings when `groups`."""
    lang = b.lang
    last: Clause = sch
    n_last, l_last = 0, -1
    for s, loc in body:
        s = s.strip()
        if not s:
            continue
        mn, ml = lang.num_marker.match(s), lang.let_marker.match(s)
        if lang.expl_re.match(s) or lang.note_re.match(s):
            last = add_special(b, sch, "explanation", s, loc)
        elif mn and lang.to_int(mn.group(1)) == n_last + 1:
            n_last += 1
            last = b.add(f"{sch.id}.{n_last}", "item", sch.id, str(n_last), None, mn.group(2), loc)
        elif groups and ml and lang.letter_index(ml.group(1)) == l_last + 1:
            l_last += 1
            letter = letter_id(ml.group(1))
            last = b.add(f"{sch.id}.{letter}", "subclause", sch.id, letter, None, ml.group(2), loc)
        else:
            b.append(last, s)


def schedule_power_items(b: Builder, sch: Clause, body: list[Line]) -> None:
    """Schedules 5-9, English side: 'N. text' items with wrapped lines and (a)/(b) sub-items."""
    lang = b.lang
    last: Clause = sch
    item: Clause | None = None
    n_last, l_last = 0, -1
    for s, loc in body:
        s = s.strip()
        if not s or re.match(r"^S\.N\.", s):
            continue
        mi = re.match(r"^(\d+)\.\s*(.*)$", s)
        ml = lang.let_marker.match(s)
        if mi and int(mi.group(1)) == n_last + 1:
            n_last += 1
            item = b.add(f"{sch.id}.{n_last}", "item", sch.id, str(n_last), None, mi.group(2), loc)
            l_last = -1
            last = item
        elif ml and item is not None and lang.letter_index(ml.group(1)) == l_last + 1:
            l_last += 1
            letter = letter_id(ml.group(1))
            last = b.add(f"{item.id}.{letter}", "subclause", item.id, letter, None, ml.group(2), loc)
        else:
            b.append(last, s)


def check_items(b: Builder, n: int) -> None:
    got = sum(1 for c in b.clauses if c.parent == f"sch{n}" and c.level == "item")
    if got != SCHEDULE_ITEMS[n]:
        raise ExtractError(f"{b.lang.code}: schedule {n} has {got} items, expected {SCHEDULE_ITEMS[n]}")


# ---- Nepali (DOCX) side

def docx_elements(path: Path) -> list[tuple[str, object, str]]:
    """Body children as ('p', text, locator) or ('t', rows, locator); rows are lists of cells, cells lists of paragraphs."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    body = root.find(W + "body")
    if body is None:
        raise ExtractError("no w:body in document.xml")

    def ptext(p: ET.Element) -> str:
        out = []
        for x in p.iter():
            if x.tag == W + "t":
                out.append(x.text or "")
            elif x.tag in (W + "tab", W + "br"):
                out.append(" ")
        return "".join(out)

    elems: list[tuple[str, object, str]] = []
    n_tbl = 0
    for k, el in enumerate(body, 1):
        if el.tag == W + "p":
            elems.append(("p", ptext(el), f"para {k}"))
        elif el.tag == W + "tbl":
            n_tbl += 1
            rows = [[[ptext(p) for p in tc.findall(W + "p")] for tc in tr.findall(W + "tc")] for tr in el.findall(W + "tr")]
            elems.append(("t", rows, f"table {n_tbl}"))
    return elems


def parse_ne(b: Builder, path: Path) -> None:
    elems = docx_elements(path)
    first_sch = next((k for k, e in enumerate(elems) if e[0] == "p" and NE.sch_header_re.match(str(e[1]).strip())), None)
    if first_sch is None:
        raise ExtractError("no schedule found in Nepali DOCX")
    lines = [(str(e[1]), e[2]) for e in elems[:first_sch] if e[0] == "p"]
    parse_body(b, lines)
    check_body_counts(b)
    # split schedule blocks
    blocks: list[tuple[int, str, list]] = []
    for e in elems[first_sch:]:
        if e[0] == "p":
            m = NE.sch_header_re.match(str(e[1]).strip())
            if m:
                blocks.append((NE.to_int(m.group(1)), e[2], []))
                continue
        if blocks:
            blocks[-1][2].append(e)
    if [n for n, _, _ in blocks] != list(range(1, 10)):
        raise ExtractError(f"ne: schedules found {[n for n, _, _ in blocks]}")
    for n, loc, content in blocks:
        paras = [(str(e[1]).strip(), e[2]) for e in content if e[0] == "p" and str(e[1]).strip()]
        tables = [e for e in content if e[0] == "t"]
        relating = ""
        if paras and paras[0][0].startswith("("):
            relating = paras.pop(0)[0]
        title = paras.pop(0)[0] if paras else ""
        extra = paras  # remaining lines (after title) outside tables
        if n == 3:
            sch = sch_header(b, n, relating, title, loc, image=True)
            for s, l in extra:
                if NE.note_re.match(s):
                    add_special(b, sch, "explanation", s, l)
                else:
                    b.warnings.append(f"{l}: sch3 text ignored: {s[:40]!r}")
            continue
        if n == 1:
            sch = sch_header(b, n, relating, title, loc)
            k = 0
            while k < len(extra) and not (NE.num_marker.match(extra[k][0]) or NE.let_marker.match(extra[k][0])):
                b.append(sch, extra[k][0])
                k += 1
            schedule_list_items(b, sch, extra[k:], groups=True)
        elif n == 2:
            sch = sch_header(b, n, relating, title, loc)
            for k, (s, l) in enumerate(extra, 1):
                b.add(f"sch2.{k}", "item", sch.id, str(k), None, s, l)
        elif n == 4:
            sch = sch_header(b, n, relating, title, loc)
            prov = 0
            for _, rows, tloc in tables:
                for r in range(0, len(rows) - 1, 2):
                    for names, lists in [(rows[r], rows[r + 1])]:
                        for c, cell in enumerate(names):
                            name = norm_space(" ".join(cell))
                            if not name:
                                continue
                            prov += 1
                            text = name + " " + " ".join(lists[c] if c < len(lists) else [])
                            b.add(f"sch4.{prov}", "item", sch.id, str(prov), None, text, f"{tloc} row {r + 2}")
            if prov != 7:
                raise ExtractError(f"ne: schedule 4 has {prov} provinces")
        else:
            sch = sch_header(b, n, relating, title, loc)
            item: Clause | None = None
            for _, rows, tloc in tables:
                for r, row in enumerate(rows, 1):
                    cells = [norm_space(" ".join(c)) for c in row]
                    if r == 1:
                        continue  # header: क्र.सं. / विषयहरू
                    rloc = f"{tloc} row {r}"
                    if len(cells) == 2 and cells[0]:
                        num = ascii_digits(cells[0])
                        item = b.add(f"sch{n}.{num}", "item", sch.id, num, None, cells[1], rloc)
                    elif len(cells) == 3 and not cells[0] and item is not None:
                        letter = letter_id(cells[1])
                        b.add(f"{item.id}.{letter}", "subclause", item.id, letter, None, cells[2], rloc)
                    elif any(cells):
                        raise ExtractError(f"ne: unexpected table row in schedule {n}: {cells}")
            check_items(b, n)
            for s, l in extra:
                b.warnings.append(f"{l}: schedule {n} text ignored: {s[:40]!r}")


# ---- English (PDF) side

FOOTNOTE_RE = re.compile(r"^\s*(Amended|Inserted|Substituted|Repealed|Added|Omitted)\b.*\bAmendment\.\s*$")


def en_lines(path: Path) -> list[Line]:
    try:
        import pypdf
    except ImportError as e:  # pragma: no cover
        raise ExtractError("pypdf is required (pip install pypdf)") from e
    reader = pypdf.PdfReader(str(path))
    out: list[Line] = []
    for pno, page in enumerate(reader.pages, 1):
        raw = (page.extract_text() or "").split("\n")
        for k, s in enumerate(raw):
            # symbol-font glyphs (U+F075, U+F03C, U+F0A3) flag amended provisions and their footnotes; not text
            s = re.sub("[\ue000-\uf8ff]", "", s)
            t = s.strip()
            if not t:
                continue
            if t == "www.lawcommission.gov.np":
                continue
            if t.isdigit() and k < 4:
                continue  # printed page number under the running head
            if FOOTNOTE_RE.match(s):
                continue
            out.append((s, f"p.{pno}"))
    return out


def parse_en(b: Builder, path: Path) -> None:
    lines = en_lines(path)
    cut = next((k for k, (s, _) in enumerate(lines) if s.strip() == "Schedule-1"), None)
    if cut is None:
        raise ExtractError("en: Schedule-1 heading not found")
    parse_body(b, lines[:cut])
    check_body_counts(b)
    blocks: list[tuple[int, str, list[Line]]] = []
    for s, loc in lines[cut:]:
        m = EN.sch_header_re.match(s.strip())
        if m:
            blocks.append((int(m.group(1)), loc, []))
        else:
            blocks[-1][2].append((s, loc))
    if [n for n, _, _ in blocks] != list(range(1, 10)):
        raise ExtractError(f"en: schedules found {[n for n, _, _ in blocks]}")
    for n, loc, body in blocks:
        body = [(s.strip(), l) for s, l in body if s.strip()]
        relating = ""
        if body and body[0][0].startswith("("):
            depth, parts = 0, []
            while body:
                s, _ = body.pop(0)
                parts.append(s)
                depth += s.count("(") - s.count(")")
                if depth <= 0:
                    break
            relating = norm_space(" ".join(parts))
        title = body.pop(0)[0] if body else ""
        if n == 3:
            sch = sch_header(b, n, relating, title, loc, image=True)
            for s, l in body:
                if EN.note_re.match(s):
                    add_special(b, sch, "explanation", s, l)
                elif b.clauses[-1].level == "explanation":
                    b.append(b.clauses[-1], s)  # wrapped line of the note
            continue
        sch = sch_header(b, n, relating, title, loc)
        if n == 1:
            k = 0
            while k < len(body) and not (EN.num_marker.match(body[k][0]) or EN.let_marker.match(body[k][0])):
                b.append(sch, body[k][0])
                k += 1
            schedule_list_items(b, sch, body[k:], groups=True)
        elif n == 2:
            for k, (s, l) in enumerate(body, 1):
                b.add(f"sch2.{k}", "item", sch.id, str(k), None, s, l)
        elif n == 4:
            names: list[str] = []
            groups: list[tuple[str, list[str], str]] = []
            n_last = 0
            for s, l in body:
                if s.startswith("Province No."):
                    names += [f"Province No. {x}" for x in re.findall(r"Province No\.\s*(\d+)", s)]
                    continue
                m = re.match(r"^(\d+)\.\s*(.*)$", s)
                if m and int(m.group(1)) == n_last + 1:
                    n_last += 1
                    if n_last == 1:
                        groups.append((names[len(groups)], [], l))
                    groups[-1][1].append(f"{n_last}. {m.group(2)}")
                elif m and int(m.group(1)) == 1:
                    n_last = 1
                    groups.append((names[len(groups)], [f"1. {m.group(2)}"], l))
                elif groups:
                    groups[-1][1][-1] += " " + s
            if len(groups) != 7:
                raise ExtractError(f"en: schedule 4 has {len(groups)} provinces")
            for k, (name, ds, l) in enumerate(groups, 1):
                b.add(f"sch4.{k}", "item", sch.id, str(k), None, name + " " + " ".join(ds), l)
        else:
            schedule_power_items(b, sch, body)
            check_items(b, n)


# --------------------------------------------------------------------------- cross-references

LST_N = r"\([०-९]+\)(?:\s*(?:,|र|वा)\s*\([०-९]+\))*"
LST_L = r"\([क-ह]\)(?:\s*(?:,|र|वा)\s*\([क-ह]\))*"
TOK_NE = re.compile(
    rf"(?<![{DEV}])धारा\s*(?P<art>[०-९]+(?:\s*(?:,|र|वा)\s*[०-९]+)*)"
    rf"|उपधारा\s*(?P<cl>{LST_N})"
    rf"|(?<![{DEV}])खण्ड\s*(?P<sub>{LST_L})"
    rf"|(?<![{DEV}])अनुसूची\s*[–-]?\s*(?P<sch>[०-९]+)"
    rf"|(?<![{DEV}])भाग\s*[–-]?\s*(?P<part>[०-९]+)"
)
LST_E = r"\((?:\d+|[a-z])\)(?:\s*(?:,|and|or)\s*\((?:\d+|[a-z])\))*"
TOK_EN = re.compile(
    r"\bArticles?\s+(?P<art>\d+(?:\s*(?:,|and|or)\s*\d+)*)"
    rf"|\b(?:sub-)?clauses?\s+(?P<lst>{LST_E})"
    r"|\bSchedules?[-\s]+(?P<sch>\d+)"
    r"|\bParts?[-\s]+(?P<part>\d+)"
)


def _vals(s: str) -> list[str]:
    return [ascii_digits(x) for x in re.findall(r"[०-९0-9]+|(?<=\()[क-हa-z](?=\))", s)]


def _ctx(own_id: str) -> tuple[str | None, str | None]:
    m = re.match(r"^art(\d+)(?:\.(\d+))?", own_id)
    return (m.group(1), m.group(2)) if m else (None, None)


def find_refs(lang: Lang, text: str, own_id: str, known: set[str]) -> list[str]:
    tok_re = TOK_NE if lang.code == "ne" else TOK_EN
    toks = []  # (start, end, slot, values)
    for m in tok_re.finditer(text):
        g = m.lastgroup
        raw = m.group(g)
        if g == "lst":
            vals = _vals(raw)
            slot = "cl" if vals and vals[0].isdigit() else "sub"
        else:
            vals = _vals(raw)
            slot = g
        toks.append((m.start(), m.end(), slot, vals))
    # chain tokens joined by "को" (ne) or "of" (en)
    link = "को" if lang.code == "ne" else "of"
    chains: list[list[tuple]] = []
    for t in toks:
        if chains and text[chains[-1][-1][1]:t[0]].strip().lower() == link:
            chains[-1].append(t)
        else:
            chains.append([t])
    order = {"part": 0, "sch": 0, "art": 1, "cl": 2, "sub": 3}
    ctx_art, ctx_cl = _ctx(own_id)
    refs: set[str] = set()
    for chain in chains:
        printed = "?" + norm_space(text[chain[0][0]:chain[-1][1]])
        if lang.code == "en":
            chain = chain[::-1]  # general -> specific
        slots: dict[str, list[str]] = {}
        ok = True
        prev = -1
        for _, _, slot, vals in chain:
            if order[slot] <= prev:
                ok = False
                break
            prev = order[slot]
            slots[slot] = vals
        if not ok:
            refs.add(printed)
            continue
        if "sch" in slots or "part" in slots:
            k = "sch" if "sch" in slots else "part"
            cands = [f"{k}{v}" for v in slots[k]]
        else:
            if "art" in slots:
                bases = [f"art{v}" for v in slots["art"]]
            elif ctx_art is None:
                refs.add(printed)
                continue
            else:
                bases = [f"art{ctx_art}"]
                if "cl" not in slots and "sub" in slots and ctx_cl is not None:
                    bases = [f"art{ctx_art}.{ctx_cl}"]
            cands = bases
            if "cl" in slots:
                cands = [f"{b}.{v}" for b in cands for v in slots["cl"]]
            if "sub" in slots:
                cands = [f"{b}.{letter_id(v)}" for b in cands for v in slots["sub"]]
        for cnd in cands:
            refs.add(cnd if cnd in known else printed)
    return sorted(refs)


# --------------------------------------------------------------------------- driver

def register_entry(root: Path, local_path: str) -> dict:
    data = tomllib.loads((root / REGISTER).read_text(encoding="utf-8"))
    for s in data.get("source", []):
        if s.get("local_path") == local_path:
            return s
    raise ExtractError(f"{local_path} is not in {REGISTER}")


def extract(raw: Path) -> dict[str, list[Clause]]:
    result: dict[str, list[Clause]] = {}
    for lang, local in SOURCES.items():
        entry = register_entry(common.ROOT, local)
        path = raw / local.removeprefix(RAW_PREFIX)
        if not path.is_file():
            raise ExtractError(f"raw file missing: {path}")
        got = sha256_file(path)
        if got != entry["sha256"]:
            raise ExtractError(f"sha256 mismatch for {path}: register {entry['sha256']}, file {got}")
        b = Builder(NE if lang == "ne" else EN, local, entry["sha256"], lossy_text)
        (parse_ne if lang == "ne" else parse_en)(b, path)
        clauses = b.finish()
        known = {c.id for c in clauses}
        for c in clauses:
            c.refs = find_refs(b.lang, c.text, c.id, known)
        if b.warnings:
            print(f"note [{lang}]: {len(b.warnings)} marker-like line starts kept as wrapped text "
                  f"(e.g. {b.warnings[0]})", file=sys.stderr)
        result[lang] = clauses
        result[lang + ":warnings"] = b.warnings  # type: ignore[assignment]
        result[lang + ":sha"] = entry["sha256"]  # type: ignore[assignment]
    return result


def run(raw: Path) -> dict:
    res = extract(raw)
    docs = []
    for lang, local in SOURCES.items():
        out = common.CORPUS / KIND / DOC / f"{lang}.jsonl"
        sha = write_clauses(out, res[lang])
        rel = f"data/corpus/np/{KIND}/{DOC}/{lang}.jsonl"
        docs.append({"doc": DOC, "lang": lang, "path": rel, "clauses": len(res[lang]),
                     "sha256": sha, "raw_file": local, "raw_sha256": res[lang + ":sha"], "as_of": AS_OF})
    write_lock_fragment(EXTRACTOR, docs)
    return {"documents": docs, "ne": res["ne"], "en": res["en"]}


def summary(res: dict) -> str:
    lines = []
    for lang in ("ne", "en"):
        cl = res[lang]
        lv: dict[str, int] = {}
        for c in cl:
            lv[c.level] = lv.get(c.level, 0) + 1
        lines.append(f"{lang}: {len(cl)} clauses; " + ", ".join(f"{k}={v}" for k, v in sorted(lv.items())))
    ne, en = {c.id for c in res["ne"]}, {c.id for c in res["en"]}
    lines.append(f"only in ne: {len(ne - en)}; only in en: {len(en - ne)}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Extract clauses from the Constitution of Nepal (ne + en).")
    ap.add_argument("--raw", type=Path, default=common.RAW, help="directory holding the registered raw files")
    args = ap.parse_args(argv)
    try:
        res = run(args.raw)
    except (ExtractError, ValueError) as e:
        print(f"FAILED: {e}", file=sys.stderr)
        return 1
    for d in res["documents"]:
        print(f"wrote {d['path']} ({d['clauses']} clauses, sha256 {d['sha256'][:12]})")
    print(summary(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
