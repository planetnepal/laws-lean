"""Clause extractor for the subordinate acts used by the constitutional competence slice.

Documents (kind = acts):
  * Local Government Operation Act 2074, Nepali current consolidation (ne);
  * Federation, Province and Local Level (Coordination and Inter-relation) Act 2077,
    Nepali current consolidation (ne) and the Law Commission English translation as enacted (en).

Output format: see FORMAT.md. Raw PDFs are untrusted data; they are only read through pypdf, their
sha256 is checked against the source register first, and nothing is ever written into the raw tree.

Run: python -m app.corpus.acts [--raw DIR]
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from . import common, repair
from .common import (CONSONANTS, Clause, ascii_digits, letter_id, norm_space, sha256_file,
                     write_clauses, write_lock_fragment)

EXTRACTOR = "acts"
CONST_DOC = "constitution-of-nepal-2072"
SOURCES_TOML = common.ROOT / "data/versions/sources.d/subordinate-acts.toml"

# (document slug, lang, register local_path relative to data/corpus/np/raw, as_of)
TARGETS = [
    ("local-government-operation-act-2074", "ne",
     "local-government-operation-act-2074/lgoa-2074-ne-lawcommission.pdf", "2081-12-18"),
    ("federal-province-local-coordination-act-2077", "ne",
     "federal-province-local-coordination-act-2077/coordination-act-2077-ne-lawcommission.pdf", "2082-04-14"),
    ("federal-province-local-coordination-act-2077", "en",
     "federal-province-local-coordination-act-2077/coordination-act-2077-en-lawcommission-2021.pdf",
     "2077-04-13 (as enacted)"),
]

# Acts other than the one being parsed that we can name in references.
KNOWN_ACTS_NE = [
    (r"स्थानीय\s+सरकार\s+सञ्?\s*चालन\s+ऐन", "local-government-operation-act-2074"),
]
KNOWN_ACTS_EN = [
    (r"Local\s+Government\s+Operation\s+Act", "local-government-operation-act-2074"),
]

D = r"[०-९0-9]+"
ALPHA = "abcdefghijklmnopqrstuvwxyz"
# Extended Devanagari letter sequence: consonants in dictionary order plus the three conjuncts.
LETTERS_NE = list(CONSONANTS) + ["क्ष", "त्र", "ज्ञ"]
DEV_NONDIGIT = "ऀ-॥॰-ॿ"


def lid(i: int) -> str:
    """ID letter for list position i (0-based). Beyond z the ID continues aa, ab, ... (see report)."""
    if i < 26 and i < len(CONSONANTS):
        return letter_id(CONSONANTS[i])
    return ALPHA[i] if i < 26 else "a" + ALPHA[(i - 26) % 26]


def letter_index(tok: str, lang: str) -> int | None:
    tok = tok.strip()
    if lang == "en":
        if re.fullmatch(r"[a-z]", tok):
            return ALPHA.index(tok)
        if re.fullmatch(r"([a-z])\1", tok):
            return 26 + ALPHA.index(tok[0])
        return None
    return LETTERS_NE.index(tok) if tok in LETTERS_NE else None


# --------------------------------------------------------------------------- PDF text

def read_pdf_lines(path: Path) -> list[tuple[int, str]]:
    """Return (page, line) pairs from pypdf, with running headers and page numbers removed."""
    import pypdf  # imported lazily so the unit tests on inline snippets do not need a PDF
    reader = pypdf.PdfReader(str(path))
    pages = [(p.extract_text() or "") for p in reader.pages]
    return clean_pages(pages)


def clean_pages(pages: list[str]) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for pno, text in enumerate(pages, 1):
        lines = text.split("\n")
        seen_nonblank = 0
        for ln in lines:
            s = ln.translate(PUA_TABLE).strip()     # private-use glyphs are list-bullet artefacts
            if not s:
                continue
            seen_nonblank += 1
            if seen_nonblank <= 3:
                if re.fullmatch(r"www\.lawcommission\.gov\.np", s):
                    continue
                if re.fullmatch(D, s) and int(ascii_digits(s)) == pno:
                    continue
            out.append((pno, s))
    return out


# --------------------------------------------------------------------------- tree

@dataclass
class Unit:
    id: str
    level: str
    kind: str                 # sec, sub, let, dot, num, sch, grp, item, pre
    parent: "Unit | None"
    number: str | None
    page: int
    heading: str | None = None
    lines: list = field(default_factory=list)      # (page, text) own lines
    children: list = field(default_factory=list)
    dotted_empty: bool = False
    note: str | None = None
    # counters for children
    n_letters: int = 0
    n_items: int = 0
    last_sub: int = 0
    last_sub_suffix: str = ""
    extra: list = field(default_factory=list)      # proviso/explanation (kind, text, page)


PUA_TABLE = {c: None for c in range(0xE000, 0xF900)}
# Bidi-mirrored list markers: some lines come out of the PDF as ")२(" instead of "(२)".
REV_MARK_RE = re.compile(rf"^\)\s*({D}[क-ह]?|[{DEV_NONDIGIT}]{{1,4}}|[a-z]{{1,2}})\s*\(\s*")
SEC_RE_NE = re.compile(rf"^({D})([क-ह]?)\s*[.=]\s+(.*)$")
SEC_RE_EN = re.compile(r"^(\d+)([A-Z]?)\.\s+(.*)$")
NUM_RE = re.compile(rf"^\(({D})([क-हa-z]?)\)\s*(.*)$")
LET_RE = re.compile(rf"^\(([{DEV_NONDIGIT}]{{1,4}}|[a-z]{{1,2}})\)\s*(.*)$")
DOT_RE = re.compile(r"^([क-ह])\.\s+(.*)$")
CHAPTER_RE = re.compile(rf"^(पररच्छेद|परिच्छेद|Chapter)\s*[-–—]?\s*({D})\b")
DOTS_RE = re.compile(r"^[.\s…]{3,}$")
FOOT_RE = re.compile(rf"[०-९0-9]{{4}}\s*द्वारा")
SCH_RE = re.compile(rf"^अनुसूची[\s\-̵̶‐-―]*({D})\s*$")
SCH_EN_RE = re.compile(rf"^Schedule[\s\-–—]*({D})\s*$", re.I)
PROV_START = {"ne": re.compile(r"^तर(\s|$)"), "en": re.compile(r"^Provided\s+(further\s+)?that\b", re.I)}
EXPL_START = {"ne": re.compile(r"^स्पष्टीकरण"), "en": re.compile(r"^Explanation\b", re.I)}
SENT = "\x00"
INLINE_SPLIT = {
    "ne": re.compile(rf"(?:(?<=[।;,:])\s+(?=तर\s|स्पष्टीकरण)|{SENT})"),
    "en": re.compile(rf"(?:(?<=[.;,:])\s+(?=Provided\s+(?:further\s+)?that\b|Explanation\b)|{SENT})"),
}


def split_pieces(text: str, lang: str) -> tuple[str, list[tuple[str, str]]]:
    """Split a unit's text into its own text and trailing provisos/explanations."""
    parts = [p.strip() for p in INLINE_SPLIT[lang].split(text)]
    parts = [p for p in parts if p]
    if not parts:
        return "", []
    lead = text.startswith(SENT) or PROV_START[lang].match(parts[0]) or EXPL_START[lang].match(parts[0])
    main, rest = ("", parts) if lead else (parts[0], parts[1:])
    pieces = [("explanation" if EXPL_START[lang].match(p) else "proviso", p) for p in rest]
    return main, pieces


class Parser:
    def __init__(self, doc: str, lang: str, source: dict, as_of: str):
        self.doc, self.lang, self.source, self.as_of = doc, lang, source, as_of
        self.units: list[Unit] = []          # document order of creation
        self.sections: dict[str, Unit] = {}
        self.warnings: list[str] = []
        self.repeal_notes: list[tuple[int, str]] = []
        self.dotted: list[Unit] = []

    # ---- helpers
    def new(self, uid, level, kind, parent, number, page, heading=None) -> Unit:
        u = Unit(uid, level, kind, parent, number, page, heading)
        if parent is not None:
            parent.children.append(u)
        self.units.append(u)
        return u

    def sec_candidate(self, text: str):
        m = (SEC_RE_NE if self.lang == "ne" else SEC_RE_EN).match(text)
        if not m:
            return None
        return int(ascii_digits(m.group(1))), m.group(2), m.group(3)

    # ---- main loop
    def parse(self, lines: list[tuple[int, str]]) -> None:
        lang = self.lang
        i, n = 0, len(lines)
        pre_re = re.compile(r"^(प्रस्तावना|Preamble)")
        while i < n and not pre_re.match(lines[i][1]):
            i += 1
        if i == n:
            raise ValueError("no preamble found")
        cur: Unit = self.new("preamble", "preamble", "pre", None, None, lines[i][0])
        in_pre = True
        sec: Unit | None = None
        stack: list[Unit] = []
        last_sec = (0, "")
        skip_title = 0
        in_sched = False
        sch: Unit | None = None
        grp: Unit | None = None
        sch_last = 0
        next_sch = 1
        while i < n:
            page, text = lines[i]
            i += 1
            # footnote lines (amendment notes) are not body text
            if FOOT_RE.search(text):
                if "खारेज" in text:
                    self.repeal_notes.append((page, norm_space(text)))
                    self._attach_repeal_note()
                if text.rstrip().endswith("द्वारा") and i < n and len(lines[i][1]) < 25:
                    i += 1
                continue
            m = CHAPTER_RE.match(text)
            if m and not in_sched:
                skip_title = 3
                in_pre = False
                continue
            # schedule start
            sm = (SCH_RE if lang == "ne" else SCH_EN_RE).match(text)
            if sm and int(ascii_digits(sm.group(1))) == next_sch and i < n and \
                    lines[i][1].lstrip().startswith("(") and re.search(r"दफा|Section", lines[i][1]):
                in_sched = True
                in_pre = False
                skip_title = 0
                sec, stack, grp, sch_last = None, [], None, 0
                sch = self.new(f"sch{next_sch}", "schedule", "sch", None, str(next_sch), page)
                next_sch += 1
                cur = sch
                continue
            if in_sched:
                cur, grp, sch_last = self._sched_line(sch, grp, sch_last, cur, page, text)
                continue
            cand = self.sec_candidate(text)
            if cand is not None and self._accept_section(cand, last_sec, lines, i - 1):
                v, suf, rest = cand
                in_pre = False
                skip_title = 0
                sid = f"s{v}" + (letter_id(suf) if suf else "")
                sec = self.new(sid, "section", "sec", None, str(v) + (letter_id(suf) if suf else ""), page)
                self.sections[sid] = sec
                last_sec = (v, suf)
                stack = [sec]
                rest = rest.strip()
                if DOTS_RE.match(rest) or not rest:
                    sec.dotted_empty = True
                    self.dotted.append(sec)
                    cur = sec
                    continue
                head, tail, extra_consumed = self._split_heading(rest, lines, i)
                i += extra_consumed
                sec.heading = head
                cur = sec
                if tail:
                    cur, stack = self._line(sec, stack, page, tail, first=True)
                continue
            if skip_title > 0:
                skip_title -= 1
                continue
            if in_pre:
                cur.lines.append((page, text))
                continue
            if sec is None:
                continue
            cur, stack = self._line(sec, stack, page, text)
        self._attach_repeal_note()

    def _attach_repeal_note(self):
        # a repeal footnote belongs to the most recent dotted unit that has no note yet
        for page, note in list(self.repeal_notes):
            for u in reversed(self.dotted):
                if u.note is None and u.page >= page - 1:
                    u.note = note
                    self.repeal_notes.remove((page, note))
                    break

    def _accept_section(self, cand, last, lines, idx) -> bool:
        v, suf, rest = cand
        lv, ls = last
        if suf:
            if v != lv:
                return False
            if self.lang == "ne":
                return suf in LETTERS_NE and (not ls or LETTERS_NE.index(suf) > LETTERS_NE.index(ls))
            return not ls or suf > ls
        if v == lv + 1:
            return True
        if lv < v <= lv + 4:
            # a gap: only accept when it looks like a section opening (heading with a colon, or repealed dots)
            joined = " ".join(l[1] for l in lines[idx:idx + 3])
            return bool(re.search(r"[:ः]", joined[:200])) or bool(DOTS_RE.match(rest.strip()))
        return False

    def _split_heading(self, rest: str, lines, i) -> tuple[str | None, str, int]:
        """Split 'heading : body' (the heading may wrap onto a following line)."""
        consumed = 0
        buf = rest
        while True:
            m = re.search(r"\s*[:ः]\s*", buf)
            if m and m.start() <= 160:
                return norm_space(buf[:m.start()]), buf[m.end():].strip(), consumed
            if consumed < 2 and i + consumed < len(lines) and len(buf) < 120:
                buf = buf + " " + lines[i + consumed][1]
                consumed += 1
                continue
            return None, rest, 0

    # ---- lines inside a section
    def _line(self, sec: Unit, stack: list[Unit], page: int, text: str, first: bool = False):
        lang = self.lang
        text = REV_MARK_RE.sub(r"(\1) ", text.strip(), count=1)
        m = NUM_RE.match(text)
        if m:
            r = self._numeric(sec, stack, page, m)
            if r is not None:
                return r
        m = LET_RE.match(text)
        if m:
            r = self._letter(sec, stack, page, m.group(1), m.group(2))
            if r is not None:
                return r
        if lang == "ne":
            m = DOT_RE.match(text)
            if m:
                r = self._dotted(sec, stack, page, m)
                if r is not None:
                    return r
        cur = stack[-1]
        if PROV_START[lang].match(text) or EXPL_START[lang].match(text):
            text = SENT + text
        cur.lines.append((page, text))
        return cur, stack

    def _find(self, stack, kinds):
        for u in reversed(stack):
            if u.kind in kinds:
                return u
        return None

    def _numeric(self, sec, stack, page, m):
        v = int(ascii_digits(m.group(1)))
        suf = m.group(2)
        body = m.group(3)
        clause = self._find(stack, ("let", "dot"))
        # An inserted item such as (११क) keeps the number of the item it follows. An inserted
        # subsection carries a suffix too, so this reading needs the open list to be at v.
        inserted = bool(suf) and clause is not None and v == clause.n_items
        n_ok = inserted or (not suf and clause is not None and v == clause.n_items + 1)
        u_ok = (not suf and v == sec.last_sub + 1) or (suf and v == sec.last_sub)
        gap_u = not suf and sec.last_sub + 1 < v <= sec.last_sub + 3
        gap_n = not suf and clause is not None and clause.n_items + 1 < v <= clause.n_items + 3
        if n_ok and u_ok:
            choose = "n"      # an open numbered list under a clause continues in preference to a new subsection
        elif n_ok:
            choose = "n"
        elif u_ok:
            choose = "u"
        elif gap_u and not gap_n:
            choose = "u"
        elif gap_n and not gap_u:
            choose = "n"
        else:
            return None
        if choose == "u":
            sec.last_sub = v
            sid = f"{sec.id}.{v}{letter_id(suf) if suf else ''}"
            u = self.new(sid, "clause", "sub", sec, f"{v}{letter_id(suf) if suf else ''}", page)
            stack[:] = [sec, u]
        else:
            clause.n_items = v
            while stack[-1] is not clause:
                stack.pop()
            number = f"{v}{letter_id(suf) if suf else ''}"
            u = self.new(f"{clause.id}.{number}", "item", "num", clause, number, page)
            stack.append(u)
        self._body(u, page, body)
        return u, stack

    def _body(self, u: Unit, page: int, body: str):
        body = body.strip()
        if not body:
            return
        if DOTS_RE.match(body):
            u.dotted_empty = True
            self.dotted.append(u)
            return
        if PROV_START[self.lang].match(body) or EXPL_START[self.lang].match(body):
            body = SENT + body
        u.lines.append((page, body))

    def _letter(self, sec, stack, page, tok, body):
        lang = self.lang
        idx = letter_index(tok, lang)
        item = self._find(stack, ("num",))
        sub = self._find(stack, ("sub",)) or sec
        # candidate contexts, deepest first
        ctxs = []
        if item is not None:
            ctxs.append(("L", item))
        ctxs.append(("C", sub))
        for kind, parent in ctxs:
            exp = parent.n_letters
            ok = False
            if idx is not None and (idx == exp or exp < idx <= exp + 2):
                ok = True
                pos = idx
            elif idx is None and exp > 0 and self._plausible_garbled(tok):
                ok = True
                pos = exp          # garbled printed letter: take the next one in sequence
            if ok:
                if idx is not None and idx != exp and kind == "L":
                    continue   # no gaps tolerated for sub-letters under numbered items
                parent.n_letters = pos + 1
                if kind == "C":
                    while stack[-1] is not parent:
                        stack.pop()
                    u = self.new(f"{parent.id}.{lid(pos)}", "subclause", "let", parent, lid(pos), page)
                else:
                    while stack[-1] is not parent:
                        stack.pop()
                    u = self.new(f"{parent.id}.{lid(pos)}", "item", "let", parent, lid(pos), page)
                stack.append(u)
                self._body(u, page, body)
                return u, stack
        return None

    def _plausible_garbled(self, tok: str) -> bool:
        return self.lang == "ne" and len(tok) <= 2

    def _dotted(self, sec, stack, page, m):
        tok, body = m.group(1), m.group(2)
        idx = letter_index(tok, "ne")
        parent = self._find(stack, ("sub",)) or sec
        exp = parent.n_letters
        if idx is None or not (idx == exp or exp < idx <= exp + 2):
            return None
        parent.n_letters = idx + 1
        while stack[-1] is not parent:
            stack.pop()
        u = self.new(f"{parent.id}.{lid(idx)}", "subclause", "dot", parent, lid(idx), page)
        stack.append(u)
        self._body(u, page, body)
        return u, stack

    # ---- schedules
    def _sched_line(self, sch, grp, sch_last, cur, page, text):
        lang = self.lang
        m = LET_RE.match(text)
        if m and sch.n_items == 0:
            idx = letter_index(m.group(1), lang)
            if idx is not None and idx == sch.n_letters:
                sch.n_letters = idx + 1
                g = self.new(f"{sch.id}.{lid(idx)}", "item", "grp", sch, lid(idx), page)
                g.lines.append((page, m.group(2)))
                return g, g, 0
        m = re.match(rf"^({D})\.\s+(.*)$", text) if lang == "ne" else re.match(r"^(\d+)\.\s+(.*)$", text)
        if m:
            v = int(ascii_digits(m.group(1)))
            parent = grp if grp is not None else sch
            last = sch_last
            if last < v <= last + 3 and (v == last + 1 or grp is not None or parent is sch):
                it = self.new(f"{parent.id}.{v}", "item", "item", parent, str(v), page)
                it.lines.append((page, m.group(2)))
                if parent is sch:
                    sch.n_items = v
                return it, grp, v
        if cur is sch or cur.kind == "grp" or cur.kind == "item":
            cur.lines.append((page, text))
        else:
            sch.lines.append((page, text))
        return cur, grp, sch_last

    # ---- finalisation
    def to_clauses(self) -> list[Clause]:
        lang = self.lang
        all_ids: set[str] = set()
        flat: list[tuple[Unit, str, str, str | None, str | None, str, int]] = []
        # (unit, id, level, parent_id, heading, text, page)

        def emit(u: Unit):
            text = norm_space(" ".join(t for _, t in u.lines))
            heading = u.heading
            if u.kind == "sch":
                head, text = self._sched_heading(u)
                heading = head
            main, pieces = split_pieces(text, lang)
            if u.dotted_empty:
                main = ""
                heading = f"[repealed] {u.note}" if u.note else "[repealed]"
            flat.append((u, u.id, u.level, u.parent.id if u.parent else None, heading, main, u.page))
            all_ids.add(u.id)
            for ch in u.children:
                emit(ch)
            k = {"proviso": 0, "explanation": 0}
            for kind, ptxt in pieces:
                k[kind] += 1
                pid = f"{u.id}.{kind}{k[kind]}"
                flat.append((None, pid, kind, u.id, None, ptxt, u.page))
                all_ids.add(pid)

        roots = [u for u in self.units if u.parent is None]
        for u in roots:
            emit(u)
        doc_garbled = self.garbled_doc(" ".join(f[5] for f in flat))
        out: list[Clause] = []
        for seq, (u, cid, level, pid, heading, text, page) in enumerate(flat, 1):
            refs = self.find_refs(text, cid, all_ids)
            quality = "garbled" if doc_garbled and re.search(r"[क-ह]", (text or "") + (heading or "")) else "clean"
            if heading and u is not None and u.dotted_empty:
                quality = "clean"
            number = u.number if u is not None else cid.rsplit(".", 1)[1].replace("proviso", "").replace("explanation", "")
            out.append(Clause(
                id=cid, seq=seq, doc=self.doc, lang=lang, level=level, parent=pid, number=number,
                heading=heading, text=text,
                source={**self.source, "locator": f"p.{page}"},
                version={"as_of": self.as_of}, refs=refs, text_quality=quality))
        repair.normalise_clauses(out)
        return out

    def _sched_heading(self, u: Unit) -> tuple[str | None, str]:
        lines = [t for _, t in u.lines]
        paren = [t for t in lines if t.startswith("(")]
        rest = [t for t in lines if not t.startswith("(")]
        heading = rest[0] if rest else None
        body = " ".join(paren + rest[1:])
        return heading, body

    @staticmethod
    def garbled_doc(text: str) -> bool:
        if not re.search(r"[क-ह]", text):
            return False
        words = re.findall(r"\S+", text)
        bad = sum(1 for w in words if GARBLE_RE.search(w))
        return bad >= max(5, 0.01 * len(words))

    # ---- references
    def find_refs(self, text: str, cid: str, ids: set[str]) -> list[str]:
        if not text:
            return []
        sec_id = cid.split(".")[0]
        text = re.sub(rf"\)\s*({D})\s*\(", r"(\1)", text)    # mirrored parentheses in the text layer
        refs = (find_refs_ne if self.lang == "ne" else find_refs_en)(text, sec_id, self.doc)
        out = []
        has_sch = any(re.fullmatch(r"sch\d+", i) for i in ids)
        for rid, printed in refs:
            if rid.startswith("~own-sch:"):          # bare schedule reference
                n = rid.split(":")[1]
                if f"sch{n}" in ids:
                    out.append(f"sch{n}")
                elif not has_sch:
                    out.append(f"{CONST_DOC}#sch{n}")
                else:
                    out.append(f"?{printed}")
            elif "#" in rid:
                out.append(rid)
            elif rid in ids and rid != cid:
                out.append(rid)
            elif rid == cid:
                continue
            else:
                out.append(f"?{printed}")
        return sorted(set(out))


GARBLE_RE = re.compile(
    "वव|न्त्|जज|"
    "(?<![ऀ-ॿ‌‍])र्|"
    "(?<![ऀ-ॿ‌‍])[ा-ौ]")


def _nums(s: str) -> list[str]:
    return [str(int(ascii_digits(x))) for x in re.findall(D, s)]


CONST_NE = r"संव\S{0,2}धानको"
KNOWN_NE = "|".join(f"(?P<ka{i}>{p})" for i, (p, _) in enumerate(KNOWN_ACTS_NE))
RE_NE = re.compile(
    rf"(?P<cart>{CONST_NE}\s+धारा\s+(?P<ca>{D})"
    rf"(?:\s+को\s+उपधारा\s+\((?P<cb>{D})\))?(?:\s+को\s+खण्ड\s+\((?P<cc>[^)\s]{{1,4}})\))?)"
    rf"|(?P<csch>{CONST_NE}\s+अनुसूची\s*[-̵‐-―]?\s*(?P<cs>{D}(?:\s*(?:,|र|वा)\s*{D})*))"
    rf"|(?P<oact>(?:{KNOWN_NE}|ऐन)[,\s]*(?:{D})?\s*को\s+दफा\s+(?P<on>{D}[क-ह]?))"
    rf"|(?P<sec>दफा\s+(?P<sa>{D}[क-ह]?)(?P<sl>(?:\s*(?:,|र|वा)\s*{D}[क-ह]?)*)"
    rf"(?:\s+को\s+उपदफा\s+\((?P<sb>{D})\))?(?:\s+को\s+खण्ड\s+\((?P<sc>[^)\s]{{1,4}})\))?)"
    rf"|(?P<sub>उपदफा\s+\((?P<ua>{D}[क-ह]?)\)(?P<ul>(?:\s*(?:,|र|वा)\s*\({D}[क-ह]?\))*)"
    rf"(?:\s+को\s+खण्ड\s+\((?P<uc>[^)\s]{{1,4}})\))?)"
    rf"|(?P<sch>अनुसूची\s*[-̵‐-―]?\s*(?P<bs>{D}))"
)


def _sec_id(num: str) -> str:
    m = re.fullmatch(rf"({D})([क-ह]?)", num.strip())
    return f"s{int(ascii_digits(m.group(1)))}" + (letter_id(m.group(2)) if m.group(2) else "")


def _clause_letter(tok: str, lang: str) -> str | None:
    i = letter_index(tok, lang)
    return None if i is None else lid(i)


def find_refs_ne(text: str, cur_sec: str, doc: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for m in RE_NE.finditer(text):
        printed = norm_space(m.group(0))
        if m.group("cart"):
            rid = f"art{int(ascii_digits(m.group('ca')))}"
            if m.group("cb"):
                rid += f".{int(ascii_digits(m.group('cb')))}"
                if m.group("cc") and _clause_letter(m.group("cc"), "ne"):
                    rid += f".{_clause_letter(m.group('cc'), 'ne')}"
            out.append((f"{CONST_DOC}#{rid}", printed))
        elif m.group("csch"):
            for n in _nums(m.group("cs")):
                out.append((f"{CONST_DOC}#sch{n}", printed))
        elif m.group("oact"):
            target = None
            for i, (_, slug) in enumerate(KNOWN_ACTS_NE):
                if m.group(f"ka{i}"):
                    target = slug
            if target and target != doc:
                out.append((f"{target}#{_sec_id(m.group('on'))}", printed))
            elif target is None:
                out.append((f"?{printed}", printed))
        elif m.group("sec"):
            first = _sec_id(m.group("sa"))
            more = [_sec_id(x) for x in re.findall(rf"{D}[क-ह]?", m.group("sl") or "")]
            if m.group("sb"):
                rid = f"{first}.{int(ascii_digits(m.group('sb')))}"
                if m.group("sc") and _clause_letter(m.group("sc"), "ne"):
                    rid += f".{_clause_letter(m.group('sc'), 'ne')}"
                out.append((rid, printed))
            else:
                out.append((first, printed))
            for s in more:
                out.append((s, printed))
        elif m.group("sub"):
            nums = [m.group("ua")] + re.findall(rf"{D}[क-ह]?", m.group("ul") or "")
            for k, x in enumerate(nums):
                mm = re.fullmatch(rf"({D})([क-ह]?)", x)
                rid = f"{cur_sec}.{int(ascii_digits(mm.group(1)))}" + (letter_id(mm.group(2)) if mm.group(2) else "")
                if k == 0 and m.group("uc") and _clause_letter(m.group("uc"), "ne"):
                    rid += f".{_clause_letter(m.group('uc'), 'ne')}"
                out.append((rid, printed))
        elif m.group("sch"):
            out.append((f"~own-sch:{int(ascii_digits(m.group('bs')))}", printed))
    return out


KNOWN_EN = "|".join(f"(?P<ka{i}>{p})" for i, (p, _) in enumerate(KNOWN_ACTS_EN))
RE_EN = re.compile(
    r"(?P<cart>Article\s+(?P<ca>\d+)(?:\s*\((?P<cb>\d+)\))?(?:\s*\((?P<cc>[a-z])\))?\s+of\s+(?:the\s+)?Constitution)"
    r"|(?P<csch>Schedules?[\s\-–]*(?P<cs>\d+(?:\s*(?:,|and|or)\s*\d+)*)\s*(?:of|to)\s+(?:the\s+)?Constitution)"
    rf"|(?P<oact>[Ss]ections?\s+(?P<on>\d+[A-Z]?)\s+of\s+(?:the\s+)?(?:(?:{KNOWN_EN})|[A-Z][A-Za-z ,()0-9]*?\bAct\b))"
    r"|(?P<sec>(?:[Cc]lause\s+\((?P<sc>[a-z]{1,2})\)\s+of\s+)?(?:[Ss]ub-?\s*[Ss]ection\s+\((?P<sb>\d+)\)\s+of\s+)?"
    r"[Ss]ections?\s+(?P<sa>\d+[A-Z]?)(?P<sl>(?:\s*(?:,|and|or)\s*\d+[A-Z]?)*))"
    r"|(?P<sub>(?:[Cc]lause\s+\((?P<uc>[a-z]{1,2})\)\s+of\s+)?[Ss]ub-?\s*[Ss]ections?\s+\((?P<ua>\d+)\)"
    r"(?P<ul>(?:\s*(?:,|and|or)\s*\(\d+\))*))"
    r"|(?P<sch>Schedules?[\s\-–]*(?P<bs>\d+))"
)


def _en_sec(n: str) -> str:
    return f"s{int(re.match(r'\d+', n).group(0))}" + (n[-1].lower() if not n[-1].isdigit() else "")


def find_refs_en(text: str, cur_sec: str, doc: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for m in RE_EN.finditer(text):
        printed = norm_space(m.group(0))
        if m.group("cart"):
            rid = f"art{int(m.group('ca'))}"
            if m.group("cb"):
                rid += f".{int(m.group('cb'))}"
                if m.group("cc"):
                    rid += f".{m.group('cc')}"
            out.append((f"{CONST_DOC}#{rid}", printed))
        elif m.group("csch"):
            for n in re.findall(r"\d+", m.group("cs")):
                out.append((f"{CONST_DOC}#sch{int(n)}", printed))
        elif m.group("oact"):
            target = None
            for i, (_, slug) in enumerate(KNOWN_ACTS_EN):
                if m.group(f"ka{i}"):
                    target = slug
            if target and target != doc:
                out.append((f"{target}#{_en_sec(m.group('on'))}", printed))
            elif target is None:
                out.append((f"?{printed}", printed))
        elif m.group("sec"):
            first = _en_sec(m.group("sa"))
            more = [_en_sec(x) for x in re.findall(r"\d+[A-Z]?", m.group("sl") or "")]
            if m.group("sb"):
                rid = f"{first}.{int(m.group('sb'))}"
                if m.group("sc"):
                    rid += f".{m.group('sc')}"
                out.append((rid, printed))
            else:
                out.append((first, printed))
            for s in more:
                out.append((s, printed))
        elif m.group("sub"):
            nums = [m.group("ua")] + re.findall(r"\d+", m.group("ul") or "")
            for k, x in enumerate(nums):
                rid = f"{cur_sec}.{int(x)}"
                if k == 0 and m.group("uc"):
                    rid += f".{m.group('uc')}"
                out.append((rid, printed))
        elif m.group("sch"):
            out.append((f"~own-sch:{int(m.group('bs'))}", printed))
    return out


# --------------------------------------------------------------------------- driver

def parse_document(lines, doc: str, lang: str, source: dict, as_of: str) -> tuple[list[Clause], Parser]:
    p = Parser(doc, lang, source, as_of)
    p.parse(lines)
    return p.to_clauses(), p


def parse_text(text: str, doc: str, lang: str, as_of: str = "test",
               file: str = "x.pdf", sha: str = "0" * 64) -> list[Clause]:
    """Parse inline text (pages separated by form feeds); used by the unit tests."""
    lines = clean_pages(text.split("\f"))
    clauses, _ = parse_document(lines, doc, lang, {"file": file, "sha256": sha}, as_of)
    return clauses


def section_gaps(clauses: list[Clause]) -> list[int]:
    nums = sorted({int(re.match(r"s(\d+)", c.id).group(1)) for c in clauses if c.level == "section"})
    return [n for n in range(1, nums[-1] + 1) if n not in nums] if nums else []


def load_register() -> dict[str, dict]:
    data = tomllib.loads(SOURCES_TOML.read_text(encoding="utf-8"))
    return {s["local_path"]: s for s in data["source"]}


def run(raw: Path, corpus: Path | None = None, log=print) -> list[dict]:
    reg = load_register()
    docs = []
    for doc, lang, rel, as_of in TARGETS:
        local_path = f"data/corpus/np/raw/{rel}"
        entry = reg[local_path]
        path = raw / rel
        if not path.is_file():
            raise FileNotFoundError(f"raw file missing: {path}")
        got = sha256_file(path)
        if got != entry["sha256"]:
            raise SystemExit(f"sha256 mismatch for {path}: got {got}, register {entry['sha256']}")
        lines = read_pdf_lines(path)
        source = {"file": local_path, "sha256": entry["sha256"]}
        clauses, parser = parse_document(lines, doc, lang, source, as_of)
        out = (corpus or common.CORPUS) / "acts" / doc / f"{lang}.jsonl"
        out_sha = write_clauses(out, clauses)
        secs = [c for c in clauses if c.level == "section"]
        garbled = sum(1 for c in clauses if c.text_quality == "garbled")
        log(f"{doc} [{lang}]: {len(clauses)} clauses, {len(secs)} sections, gaps {section_gaps(clauses)}, "
            f"{garbled} garbled -> {out}")
        docs.append({"doc": doc, "lang": lang, "path": str(out.relative_to(common.ROOT) if corpus is None else Path("data/corpus/np") / out.relative_to(corpus)), "clauses": len(clauses), "sha256": out_sha,
                     "raw_file": local_path, "raw_sha256": entry["sha256"], "as_of": as_of})
    return docs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", type=Path, default=common.RAW, help="raw corpus directory (read-only)")
    args = ap.parse_args(argv)
    docs = run(args.raw)
    frag = write_lock_fragment(EXTRACTOR, docs)
    print(f"lock fragment: {frag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
