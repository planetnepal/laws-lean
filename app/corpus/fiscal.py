"""Clause extractor for the fiscal slice of the pilot.

Inputs (registered in data/versions/sources.d/fiscal.toml, kind = acts):
  * Intergovernmental Fiscal Arrangement Act 2074, whole act (Law Commission consolidation);
  * Income Tax Act 2058, Schedule 1 only, for FY 2082/83 (IRD consolidation) and FY 2083/84
    (Law Commission consolidation).

The output format is specified in FORMAT.md. Raw PDFs are untrusted data: they are only read as
bytes by pypdf (pure-Python text extraction); nothing in them is executed or imported, and nothing
is written to the raw directory.

Text-layer quirks handled here (the text itself is never corrected, only the layout is removed):
  * page headers, page numbers and the footnote block below the separator line are dropped;
  * footnote marks glued to the text (IRD file: "424(1)", "(१४)446", "ऐनको 451दफा"; Law Commission
    file: "¥", "β") are removed;
  * a broken glyph mapping turns some marker characters into others: clause (ख) shows as "(ि)",
    (च) as "(र्)", and in the FY 2083/84 file brackets are sometimes reversed (")ि("); the marker
    is accepted only if it is the letter that the sequence expects, so a stray bracket in running
    text cannot start a clause.
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

from pypdf import PdfReader

from . import common
from .repair import normalise_clauses
from .common import Clause, ascii_digits, letter_id, norm_space, sha256_file, write_clauses, write_lock_fragment

EXTRACTOR = "fiscal"
REGISTER = common.ROOT / "data/versions/sources.d/fiscal.toml"
RAW_PREFIX = "data/corpus/np/raw/"
CONSTITUTION = "constitution-of-nepal-2072"

IGFA = "np-igfa-2074"
ITA = "np-income-tax-act-2058"

D = "०-९0-9"
DEVANAGARI_LETTER = re.compile(r"[ऄ-हा-ॏॐ-ॣ]")
# Glyph-mapping garbles that occur in clause markers: expected letter -> characters that stand for it.
LETTER_ALIASES = {"ख": ("ि",), "च": ("र्",)}
SUFFIX_ALIASES = {"ि": "ख", "र्": "च"}
DELETED_NOTE = "[deleted in source]"


# --------------------------------------------------------------------------- source handling

@dataclass
class Source:
    doc: str
    local_path: str
    sha256: str
    as_of: str
    out_name: str  # file name inside the document folder, e.g. "ne.jsonl"
    lossy: bool = True  # text layer known to be lossy -> clauses with words are marked garbled
    strip_footnote_digits: bool = False  # IRD: footnote numbers are glued to the text


def load_register(register: Path = REGISTER) -> dict[str, dict]:
    with register.open("rb") as fh:
        data = tomllib.load(fh)
    return {s["local_path"]: s for s in data["source"] if "local_path" in s}


def raw_path(raw_dir: Path, local_path: str) -> Path:
    if not local_path.startswith(RAW_PREFIX):
        raise ValueError(f"unexpected local_path {local_path!r}")
    return raw_dir / local_path[len(RAW_PREFIX):]


def verify(raw_dir: Path, source: Source) -> Path:
    path = raw_path(raw_dir, source.local_path)
    if not path.is_file():
        raise FileNotFoundError(f"raw file missing: {path}")
    actual = sha256_file(path)
    if actual != source.sha256:
        raise ValueError(f"{source.local_path}: sha256 {actual} differs from the register's {source.sha256}")
    return path


# --------------------------------------------------------------------------- page text -> lines

HEADER_RES = (
    re.compile(r"^\s*www\.lawcommission\.gov\.np\s*$"),
    re.compile(r"^\s*\d{1,3}\s*$"),         # bare page number
    re.compile(r"^\s*\(\d{1,3}\)\s*$"),     # IRD page header "(157)"
)
DOTS_ONLY = re.compile(r"^[.…\s]{3,}$")
FOOTNOTE_DIGITS = re.compile(rf"(?<![0-9०-९,])[0-9]{{3}}(?=\(|[ऀ-ॿ]|,|\.{{2,}}|\s*$)")


def clean_line(line: str, source: Source) -> str:
    line = re.sub("[\ue000-\uf8ff]", "", line).replace("¥", "").replace("β", "")  # footnote-mark glyphs
    if source.strip_footnote_digits:
        line = FOOTNOTE_DIGITS.sub("", line)
    line = norm_space(line)
    # reversed brackets at the start of a marker: ")ि(" -> "(ि)"
    return re.sub(r"^\)([^\s()]{1,3})\(", r"(\1)", line)


def page_lines(path: Path, source: Source) -> list[tuple[int, str]]:
    """Text of every page as (page, line), without headers and footnote blocks."""
    out: list[tuple[int, str]] = []
    for pno, page in enumerate(PdfReader(str(path)).pages, 1):
        for raw in (page.extract_text() or "").split("\n"):
            if not raw.strip():
                if len(raw) >= 30:  # long whitespace-only line: separator above the footnote block
                    break
                continue
            if any(r.match(raw) for r in HEADER_RES):
                continue
            line = clean_line(raw, source)
            if not line or DOTS_ONLY.match(line):
                continue
            out.append((pno, line))
    return out


# --------------------------------------------------------------------------- units

@dataclass
class Unit:
    id: str
    level: str
    parent: "Unit | None"
    number: str | None
    page: int
    heading: str | None = None
    parts: list[str] = field(default_factory=list)
    sec_ctx: str = ""          # id of the nearest section / schedule section (for relative refs)
    sub_ctx: str | None = None  # id of the nearest numbered subsection
    # sequence state of the children
    last_sub: tuple[int, str] | None = None
    last_letter: str | None = None
    last_item: int = 0
    n_prov: int = 0
    n_expl: int = 0
    n_children: int = 0

    @property
    def text(self) -> str:
        return norm_space(" ".join(self.parts))


def next_letter(letter: str | None) -> str:
    if letter is None:
        return common.CONSONANTS[0]
    i = common.CONSONANTS.index(letter)
    return common.CONSONANTS[i + 1]


def split_num(token: str) -> tuple[int, str] | None:
    """'४क' / '4a' / '16ि' -> (4, 'क'); None unless the token is digits plus an optional letter."""
    m = re.fullmatch(rf"([{D}]+)([क-हि]|र्)?", token)
    if not m:
        return None
    suffix = SUFFIX_ALIASES.get(m.group(2) or "", m.group(2) or "")
    return int(ascii_digits(m.group(1))), suffix


def num_id(n: int, suffix: str) -> str:
    return f"{n}{letter_id(suffix) if suffix else ''}"


def expected_nums(last: tuple[int, str] | None) -> set[tuple[int, str]]:
    """Numbers that may follow `last` ((4, ''), (4, 'क')): the next integer or the next suffix letter."""
    if last is None:
        return {(1, "")}
    n, suffix = last
    return {(n + 1, ""), (n, next_letter(suffix or None))}


def letter_of(token: str, expected: str) -> bool:
    return token == expected or token in LETTER_ALIASES.get(expected, ())


MARKER = re.compile(r"^\(\s*([^\s()]{1,5})\s*\)\s*(.*)$")
SECTION = re.compile(rf"^([{D}]+)([क-ह]?)\s*\.\s+(\S.*)$")
SCHEDULE_HEADER = re.compile(rf"^अनुसू(?:र्|च)ी\s*[-–—]?\s*([{D}]+)\s*$")
CHAPTER = re.compile(rf"^पररच्छेद\s*[-–—]?\s*[{D}]+\s*$")
PROVISO = re.compile(r"^(?:तर|िर)(?=[\s,]|$)\s*,?\s*")
EXPLANATION = re.compile(r"^स्प\S{0,3}\s*टीकरण\S*?ः\s*")
# A line that starts "(क) मा उल्लिखित" or "(१) वा (२) बमोजजम" is a wrapped reference, not a new unit.
POSTPOSITION_START = re.compile(r"^(?:मा|को|का|की|ले|लाई|वा|िा|र|भन्दा|भन्त्दा|बमोजजम|बमोशजम|बमोखजम)(?=[\s,.:;]|$)")
TABLE_ROW_END = re.compile(r"।-\s*$")
HEADING_COLON = re.compile(r"ः(?=\s|$)")


class Parser:
    """Builds Units from the cleaned line stream of one document or schedule."""

    def __init__(self, doc: str, sections: bool, subs: bool = True):
        self.doc = doc
        self.subs = subs  # numbered subsections allowed directly under the root
        self.sections = sections  # numbered sections expected as top-level markers
        self.units: list[Unit] = []
        self.root: Unit | None = None
        self.cur: Unit | None = None
        self.cur_sub: Unit | None = None
        self.cur_let: Unit | None = None
        self.item_parent: Unit | None = None
        self.section_parent: Unit | None = None  # schedule that owns schedule sections
        self.last_section: tuple[int, str] | None = None

    # -- unit creation
    def new(self, uid: str, level: str, parent: Unit | None, number: str | None, page: int,
            heading: str | None = None) -> Unit:
        u = Unit(uid, level, parent, number, page, heading)
        self.units.append(u)
        if parent is not None:
            parent.n_children += 1
        self.cur = u
        return u

    def start_section(self, page: int, n: int, suffix: str) -> Unit:
        label = num_id(n, suffix)
        if self.section_parent is not None:
            uid, level = f"{self.section_parent.id}.{label}", "section"
        else:
            uid, level = f"s{label}", "section"
        u = self.new(uid, level, self.section_parent, label, page)
        u.sec_ctx = uid
        self.root, self.cur_sub, self.cur_let, self.item_parent = u, None, None, None
        return u

    def start_sub(self, page: int, n: int, suffix: str) -> Unit:
        root = self.root
        label = num_id(n, suffix)
        u = self.new(f"{root.id}.{label}", "clause", root, label, page)
        u.sec_ctx, u.sub_ctx = root.sec_ctx, u.id
        root.last_sub = (n, suffix)
        self.cur_sub, self.cur_let, self.item_parent = u, None, None
        return u

    def start_letter(self, page: int, letter: str) -> Unit:
        parent = self.cur_sub or self.root
        lid = letter_id(letter)
        level = "subclause" if self.cur_sub else "clause"
        u = self.new(f"{parent.id}.{lid}", level, parent, lid, page)
        u.sec_ctx, u.sub_ctx = self.root.sec_ctx, (self.cur_sub.id if self.cur_sub else None)
        parent.last_letter = letter
        self.cur_let, self.item_parent = u, u
        return u

    def start_item(self, page: int, n: int) -> Unit:
        parent = self.item_parent
        u = self.new(f"{parent.id}.{n}", "item", parent, str(n), page)
        u.sec_ctx, u.sub_ctx = self.root.sec_ctx, (self.cur_sub.id if self.cur_sub else None)
        parent.last_item = n
        return u

    def start_proviso(self, page: int) -> Unit:
        parent = self.cur_let or self.cur_sub or self.root
        parent.n_prov += 1
        u = self.new(f"{parent.id}.proviso{parent.n_prov}", "proviso", parent, str(parent.n_prov), page)
        u.sec_ctx, u.sub_ctx = self.root.sec_ctx, (self.cur_sub.id if self.cur_sub else None)
        self.item_parent = u
        return u

    def start_explanation(self, page: int) -> Unit:
        parent = self.cur_sub or self.root
        parent.n_expl += 1
        u = self.new(f"{parent.id}.explanation{parent.n_expl}", "explanation", parent, str(parent.n_expl), page)
        u.sec_ctx, u.sub_ctx = self.root.sec_ctx, (self.cur_sub.id if self.cur_sub else None)
        self.item_parent = None
        return u

    # -- line classification
    def feed(self, lines: deque[tuple[int, str]]) -> None:
        while lines:
            page, line = lines.popleft()
            if self.root is None and not self.sections:
                raise ValueError("parser needs a root before feeding lines")
            if self.try_section(page, line, lines) or self.try_marker(page, line) or self.try_special(page, line):
                continue
            if self.cur is not None:
                self.cur.parts.append(line)

    def try_section(self, page: int, line: str, lines: deque) -> bool:
        if not self.sections:
            return False
        m = SECTION.match(line)
        if not m:
            return False
        if (int(ascii_digits(m.group(1))), m.group(2)) not in expected_nums(self.last_section):
            return False
        n, suffix = int(ascii_digits(m.group(1))), m.group(2)
        # heading runs up to the first "ः" (rendered "ाः" in the broken font) or the first "(N)" marker
        rest, used = m.group(3), 0
        for _ in range(4):
            colon = HEADING_COLON.search(rest)
            paren = re.search(rf"\s\(\s*[{D}]+\s*\)(?:\s|$)", rest)
            cut = None
            if colon and (not paren or colon.start() < paren.start()):
                cut, skip = colon.start(), colon.end()
            elif paren:
                cut, skip = paren.start(), paren.start()
            if cut is not None:
                heading, remainder = rest[:cut], rest[skip:]
                break
            if not lines or used >= 3:
                heading, remainder = rest, ""
                break
            used += 1
            rest = f"{rest} {lines.popleft()[1]}"
        else:
            heading, remainder = rest, ""
        u = self.start_section(page, n, suffix)
        self.last_section = (n, suffix)
        u.heading = norm_space(heading)
        if remainder.strip():
            lines.appendleft((page, norm_space(remainder)))
        return True

    def try_marker(self, page: int, line: str) -> bool:
        m = MARKER.match(line)
        if not m or self.root is None or TABLE_ROW_END.search(line):
            return False
        token, rest = m.group(1), m.group(2)
        if POSTPOSITION_START.match(rest):
            return False
        num = split_num(token)
        if num is not None:
            if self.subs and num in expected_nums(self.root.last_sub):
                self.start_sub(page, *num)
                self.cur.parts.append(rest)
                return True
            if (self.item_parent is not None and num[1] == "" and num[0] == self.item_parent.last_item + 1):
                self.start_item(page, num[0])
                self.cur.parts.append(rest)
                return True
            return False
        container = self.cur_sub or self.root
        exp = next_letter(container.last_letter)
        if letter_of(token, exp):
            self.start_letter(page, exp)
            self.cur.parts.append(rest)
            return True
        return False

    def try_special(self, page: int, line: str) -> bool:
        if self.root is None:
            return False
        m = PROVISO.match(line)
        if m:
            self.start_proviso(page)
            self.cur.parts.append(line[m.end():])
            return True
        m = EXPLANATION.match(line)
        if m:
            self.start_explanation(page)
            self.cur.parts.append(line[m.end():])
            return True
        return False


# --------------------------------------------------------------------------- references

NUM = rf"([{D}]+)([क-ह]?)"
SUB = rf"\(\s*[{D}]+[क-हि]?\s*\)"
LET = r"\(\s*(?:[क-ह]|ि|र्)\s*\)"
SEP = r"\s*(?:,|‚|र|वा|िा)\s*"
SUBLIST = rf"{SUB}(?:{SEP}{SUB})*"
LETLIST = rf"{LET}(?:{SEP}{LET})*"
REF_RE = re.compile(
    rf"(?P<csch>संविधानको\s*अनुसू(?:र्|च)ी\s*[-–—]?\s*(?P<csn>[{D}]+))"
    rf"|(?P<cart>संविधानको\s*धारा\s*(?P<cn>[{D}]+)(?P<cs>[क-ह]?)(?:\s*को\s*उपधारा\s*(?P<csub>{SUBLIST}))?(?:\s*को\s*खण्ड\s*(?P<clet>{LETLIST}))?)"
    rf"|(?P<dafa>(?<!उप)दफा\s*(?P<dnums>{NUM}(?:{SEP}{NUM})*)\.?(?:\s*को\s*उपदफा\s*(?P<dsub>{SUBLIST})(?:{SEP}उपदफा\s*(?P<dsub2>{SUBLIST}))?)?(?:\s*को\s*खण्ड\s*(?P<dlet>{LETLIST}))?)"
    rf"|(?P<upa>उपदफा\s*(?P<usub>{SUBLIST})(?:\s*को\s*खण्ड\s*(?P<ulet>{LETLIST}))?)"
    rf"|(?P<sch>अनुसू(?:र्|च)ी\s*[-–—]?\s*(?P<sn>[{D}]+))"
    rf"|(?P<khanda>खण्ड\s*(?P<klet>{LETLIST}))"
)
LEFTOVER = re.compile(rf"(?:उपदफा|दफा|उपधारा|धारा)\s*[({D}]\S*")


def _subs(s: str | None) -> list[str]:
    out = []
    for m in re.finditer(rf"\(\s*([{D}]+)([क-हि]?)\s*\)", s or ""):
        out.append(num_id(int(ascii_digits(m.group(1))), SUFFIX_ALIASES.get(m.group(2), m.group(2))))
    return out


def _lets(s: str | None) -> list[str]:
    out = []
    for m in re.finditer(r"\(\s*([क-ह]|ि|र्)\s*\)", s or ""):
        out.append(letter_id(SUFFIX_ALIASES.get(m.group(1), m.group(1))))
    return out


def _combine(base: str, subs: list[str], lets: list[str]) -> list[str]:
    if not subs:
        return [base]
    if not lets:
        return [f"{base}.{s}" for s in subs]
    return [f"{base}.{s}.{lt}" for s in subs for lt in lets]


def extract_refs(text: str, sec_ctx: str, sub_ctx: str | None) -> list[str]:
    """Resolve the references in `text`; `sec_ctx` / `sub_ctx` anchor relative ones ("उपदफा (२)")."""
    refs: list[str] = []
    masked = text
    for m in REF_RE.finditer(text):
        masked = masked[:m.start()] + " " * (m.end() - m.start()) + masked[m.end():]
        if m.group("csch"):
            refs.append(f"{CONSTITUTION}#sch{int(ascii_digits(m.group('csn')))}")
        elif m.group("cart"):
            base = f"art{num_id(int(ascii_digits(m.group('cn'))), m.group('cs'))}"
            refs += [f"{CONSTITUTION}#{r}" for r in _combine(base, _subs(m.group("csub")), _lets(m.group("clet")))]
        elif m.group("dafa"):
            owner = None
            if re.search(r"अनुसू(?:र्|च)ीको\s*$", text[:m.start()]):
                owner = sec_ctx.split(".")[0]  # "यस अनुसूचीको दफा १": a section of the schedule itself
            for nm in re.finditer(NUM, m.group("dnums")):
                label = num_id(int(ascii_digits(nm.group(1))), nm.group(2))
                base = f"{owner}.{label}" if owner else f"s{label}"
                single = len(re.findall(NUM, m.group("dnums"))) == 1
                refs += _combine(base, (_subs(m.group("dsub")) + _subs(m.group("dsub2"))) if single else [],
                                 _lets(m.group("dlet")) if single else [])
        elif m.group("upa"):
            if sec_ctx:
                refs += _combine(sec_ctx, _subs(m.group("usub")), _lets(m.group("ulet")))
            else:
                refs.append("?" + norm_space(m.group(0)))
        elif m.group("sch"):
            refs.append(f"sch{int(ascii_digits(m.group('sn')))}")
        elif m.group("khanda"):
            anchor = sub_ctx or sec_ctx
            if anchor:
                refs += [f"{anchor}.{lt}" for lt in _lets(m.group("klet"))]
            else:
                refs.append("?" + norm_space(m.group(0)))
    for m in LEFTOVER.finditer(masked):
        refs.append("?" + norm_space(m.group(0)))
    return sorted(set(refs))


# --------------------------------------------------------------------------- Schedule 4 table

ROW_COMPLETE = re.compile(rf"\s[{D}]+\s+[{D}]+\s+[{D}]+\s*$")
ROW_START = re.compile(rf"^([{D}]+)\s+(\S.*)$")


def parse_royalty_table(sch: Unit, lines: deque, parser: Parser) -> None:
    """IGFA Schedule 4: column header, five rows (head + three percentages), then the notes."""
    row: Unit | None = None
    n_row = 0
    notes = False
    while lines:
        page, line = lines.popleft()
        if row is not None and not ROW_COMPLETE.search(" " + row.text):
            row.parts.append(line)
            continue
        m = ROW_START.match(line)
        if not notes and m and int(ascii_digits(m.group(1))) == n_row + 1:
            n_row += 1
            row = parser.new(f"{sch.id}.{n_row}", "item", sch, str(n_row), page)
            row.sec_ctx = sch.id
            row.parts.append(m.group(2))
            continue
        row = None
        if line.startswith("क्र.सं"):
            sch.parts.append(line)  # column header: what the three numbers mean
        elif line.startswith("द्रष्टब्य"):
            notes = True
        elif notes and (m2 := MARKER.match(line)) and split_num(m2.group(1)) == (sch.n_expl + 1, ""):
            sch.n_expl += 1
            note = parser.new(f"{sch.id}.explanation{sch.n_expl}", "explanation", sch, str(sch.n_expl), page)
            note.sec_ctx = sch.id
            note.parts.append(m2.group(2))
            parser.cur = note
        elif parser.cur is not None:
            parser.cur.parts.append(line)


# --------------------------------------------------------------------------- documents

def schedule_blocks(lines: list[tuple[int, str]], first: int = 1, last: int | None = None):
    """Yield (number, page, header_index, lines_after_header) for the schedules in `lines`."""
    heads = [i for i, (_, ln) in enumerate(lines) if SCHEDULE_HEADER.match(ln)]
    for k, i in enumerate(heads):
        n = int(ascii_digits(SCHEDULE_HEADER.match(lines[i][1]).group(1)))
        if n < first or (last is not None and n > last):
            continue
        end = heads[k + 1] if k + 1 < len(heads) else len(lines)
        yield n, lines[i][0], lines[i + 1:end]


def parse_schedule(doc: str, n: int, page: int, body: list[tuple[int, str]], sections: bool) -> list[Unit]:
    parser = Parser(doc, sections=sections, subs=sections)
    sch = parser.new(f"sch{n}", "schedule", None, str(n), page)
    sch.sec_ctx = sch.id
    parser.root = sch
    parser.section_parent = sch if sections else None
    lines: deque = deque(body)
    # applicability line "(दफा ३ को उपदफा (१) साँग सम्बन्धित)"
    if lines and lines[0][1].startswith("(") and "दफा" in lines[0][1]:
        sch.parts.append(lines.popleft()[1])
    # title: lines up to the first marker, column header or section
    title: list[str] = []
    while lines:
        _, ln = lines[0]
        if MARKER.match(ln) or (sections and SECTION.match(ln)) or ln.startswith("क्र.सं"):
            break
        title.append(lines.popleft()[1])
    sch.heading = norm_space(" ".join(title)) or None
    if doc == IGFA and n == 4:
        parse_royalty_table(sch, lines, parser)
    else:
        if sections:
            parser.root = sch
        parser.feed(lines)
    return parser.units


def preamble_unit(lines: list[tuple[int, str]]) -> tuple[Unit | None, list[tuple[int, str]]]:
    """IGFA: the preamble runs from "प्रस्तावना" to the first chapter heading."""
    start = next((i for i, (_, ln) in enumerate(lines) if ln.startswith("प्रस्ता")), None)
    end = next((i for i, (_, ln) in enumerate(lines) if CHAPTER.match(ln)), None)
    if start is None or end is None:
        raise ValueError("IGFA: preamble or first chapter heading not found")
    u = Unit("preamble", "preamble", None, None, lines[start][0])
    first = re.sub(r"^प्रस्ता\S*?ः\s*", "", lines[start][1])
    u.parts = [first] + [ln for _, ln in lines[start + 1:end]]
    return u, lines[end:]


def skip_chapters(lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Drop each chapter heading line and the title line that follows it."""
    out, i = [], 0
    while i < len(lines):
        if CHAPTER.match(lines[i][1]):
            i += 2
            continue
        out.append(lines[i])
        i += 1
    return out


def finalize(units: list[Unit], source: Source) -> list[Clause]:
    clauses: list[Clause] = []
    for seq, u in enumerate(units, 1):
        text, heading = u.text, u.heading
        if u.n_children == 0 and re.fullmatch(r"[.…\s]*", text) and u.level not in ("schedule",):
            if u.level != "preamble" and (not text or "." in text):
                text, heading = "", (heading + " " if heading else "") + DELETED_NOTE
        if re.fullmatch(r"[.…\s]*", text) and text:
            text = ""
        quality = "clean"
        if source.lossy and (DEVANAGARI_LETTER.search(text) or (heading and DEVANAGARI_LETTER.search(heading))):
            quality = "garbled"
        clauses.append(Clause(
            id=u.id, seq=seq, doc=source.doc, lang="ne", level=u.level,
            parent=u.parent.id if u.parent else None, number=u.number, heading=heading or None, text=text,
            refs=extract_refs(text, u.sec_ctx, u.sub_ctx),
            text_quality=quality,
            source={"file": source.local_path, "sha256": source.sha256, "locator": f"p.{u.page}"},
            version={"as_of": source.as_of},
        ))
    normalise_clauses(clauses)
    return clauses


def extract_igfa(path: Path, source: Source) -> list[Clause]:
    lines = page_lines(path, source)
    pre, lines = preamble_unit(lines)
    lines = skip_chapters(lines)
    first_sched = next(i for i, (_, ln) in enumerate(lines) if SCHEDULE_HEADER.match(ln))
    parser = Parser(IGFA, sections=True)
    parser.feed(deque(lines[:first_sched]))
    units = [pre] + parser.units
    for n, page, body in schedule_blocks(lines[first_sched:]):
        units += parse_schedule(IGFA, n, page, body, sections=False)
    return finalize(units, source)


def extract_income_tax_schedule1(path: Path, source: Source) -> list[Clause]:
    lines = page_lines(path, source)
    for n, page, body in schedule_blocks(lines, first=1, last=1):
        if body and body[0][1].startswith("(दफा"):  # the real schedule, not a reference
            return finalize(parse_schedule(ITA, 1, page, body, sections=True), source)
    raise ValueError(f"{source.local_path}: Schedule 1 not found")


# --------------------------------------------------------------------------- CLI

def sources() -> list[tuple[Source, str]]:
    reg = load_register()
    spec = [
        (IGFA, "data/corpus/np/raw/np-igfa-2074/lawcommission-np.pdf", "amended up to 2075-11-19 BS",
         "ne.jsonl", False, "igfa"),
        (ITA, "data/corpus/np/raw/np-income-tax-act-2058/ird-np-amended-fa2082.pdf",
         "FY 2082/83 (Finance Act 2082)", "ne.fy2082-83.jsonl", True, "ita82"),
        (ITA, "data/corpus/np/raw/np-income-tax-act-2058/lawcommission-np.pdf",
         "FY 2083/84 (Finance Act 2083)", "ne.fy2083-84.jsonl", False, "ita83"),
    ]
    out = []
    for doc, local, as_of, name, strip_digits, key in spec:
        if local not in reg:
            raise KeyError(f"{local} is not in {REGISTER}")
        out.append((Source(doc, local, reg[local]["sha256"], as_of, name, strip_footnote_digits=strip_digits), key))
    return out


def run(raw_dir: Path, out_dir: Path) -> list[dict]:
    docs = []
    for source, key in sources():
        path = verify(raw_dir, source)
        clauses = extract_igfa(path, source) if key == "igfa" else extract_income_tax_schedule1(path, source)
        target = out_dir / "acts" / source.doc / source.out_name
        digest = write_clauses(target, clauses)
        try:
            rel = target.relative_to(common.ROOT)
        except ValueError:
            rel = target
        docs.append({"doc": source.doc, "lang": "ne", "path": str(rel), "clauses": len(clauses), "sha256": digest,
                     "raw_file": source.local_path, "raw_sha256": source.sha256, "as_of": source.as_of})
        print(f"{rel}: {len(clauses)} clauses", file=sys.stderr)
    return docs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m app.corpus.fiscal", description=__doc__.splitlines()[0])
    ap.add_argument("--raw", type=Path, default=common.RAW, help="directory holding the raw files (read-only)")
    ap.add_argument("--out", type=Path, default=common.CORPUS, help="corpus output directory")
    args = ap.parse_args(argv)
    docs = run(args.raw, args.out)
    common.CORPUS = args.out  # write_clauses/write_lock_fragment write beneath the chosen corpus directory
    print(write_lock_fragment(EXTRACTOR, docs), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
