#!/usr/bin/env python3
"""Build the document for counsel from the briefs: lawyer-packet.md and, with pandoc, lawyer-packet.docx.

The briefs, ABOUT.md, OVERVIEW.md, ADOPTED.md and SOURCES.md are the source. Edit those and rebuild,
never the packet. Everything from "## For our records" to the end of a brief is left out.
"""
import re
import shutil
import subprocess
import tomllib
import zipfile
from pathlib import Path
from urllib.parse import unquote
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
TITLE = "Questions for counsel"
SUBTITLE = "Nepal’s federal powers, revenue sharing and income tax"
DATE = "15 December 2026"
PARTS = [
    ("A", "How the Constitution’s lists work together", [f"laws-lean-dh0.7.9.{i}" for i in (4, 7, 6, 5, 8)]),
    ("B", "Sharing revenue", [f"laws-lean-dh0.7.9.{i}" for i in (2, 3)]),
    ("C", "Income tax", [f"laws-lean-dh0.7.9.{i}" for i in (1, 10, 11)]),
    ("D", "What particular Schedule items cover", [f"laws-lean-dh0.1.5.{i}" for i in range(1, 10)]),
]
NUMBER = {bead: n for n, bead in enumerate((b for _, _, ids in PARTS for b in ids), 1)}
CUT = "## For our records"

# Index of provisions: label, pattern, and the questions to look in (None = all).
A, LISTS = set(range(1, 6)), {*range(1, 6), *range(11, 20)}
CONSTITUTION = [
    ("Article 56(2)", r"56\(2\)"), ("Article 56(4)", r"56\(4\)"), ("Article 57(2)", r"57\(2\)"),
    ("Article 57(4)", r"57\(4\)"), ("Article 57(5)", r"57\(5\)|57\(4\)-\(5\)"),
    ("Article 57(6) and (7)", r"57\(6\)|57\(7\)"), ("Article 58", r"Art(?:\.|icle) 58\b"),
    ("Article 59(2)", r"59\(2\)"), ("Article 214(2)", r"214\(2\)"), ("Article 220", r"Art\. 220"),
    ("Article 221(2)", r"221\(2\)"), ("Article 226", r"226\([12]\)"), ("Article 228", r"Art\. 228"),
    ("Article 229(1)", r"229\(1\)"),
]
ACTS = [
    ("Local Government Operation Act 2074", [
        (f"Section 11({n})", rf"(?:s\.|[Ss]ection) 11\({n}\)", LISTS) for n in (2, 4, 5, 6, 7)] + [
        ("Section 73(4)", r"73\(4\)", {7}), ("Section 93", r"s\. 93", {7})]),
    ("Intergovernmental Fiscal Arrangement Act 2074", [
        ("Section 5(2)", r"s\. 5\(2\)", {6}), ("Section 6", r"s\. 6\(", {6}), ("Section 6A (६क)", r"6A", {6}),
        ("Section 7(2)", r"7\(2\)", {6, 7}), ("Section 7(3)", r"7\(3\)", {6, 7}), ("Schedule 4", r"Schedule.4", {6, 7})]),
    ("Income Tax Act 2058", [
        ("Section 50", r"[Ss]ection 50", {8, 9, 10}), ("Schedule 1 §1(1)(क), 1% on the first band", r"§1\(1\)\(क\)|1% first-band", {8, 9, 10}),
        ("Schedule 1 §1(1)(क), proviso", r"[Pp]roviso", {8, 9, 10}), ("Schedule 1 §1(2), couples", r"§1\(2\)", {8, 9, 10}),
        ("Schedule 1 §1(11), women’s rebate", r"§1\(11\)", {8, 9, 10})]),
]
SCHEDULES = {5: ("federal", 35), 6: ("provincial", 21), 7: ("federal and provincial", 25), 8: ("local", 22), 9: ("all three levels", 15)}
SUBJECT = {
    "5.1": "defence", "5.4": "police, law and order", "5.5": "banking and monetary policy", "5.8": "telecommunications and broadcasting",
    "5.9": "federal taxes and fees", "5.11": "water resource policy", "5.12": "electricity transmission lines", "5.15": "universities and central libraries",
    "5.17": "Local Level affairs", "5.19": "civil aviation", "5.20": "national transport, railways, highways", "5.23": "atomic energy, air space, astronomy",
    "5.24": "intellectual property", "5.26": "mines excavation", "5.27": "national environment, parks, forest policy", "5.29": "land use, settlement and tourism policy",
    "5.32": "social security", "5.34": "archaeological sites", "5.35": "unlisted subjects", "6.1": "provincial police, law and order",
    "6.2": "financial institutions, cooperatives", "6.3": "radio and television", "6.4": "provincial taxes and fees", "6.7": "electricity, irrigation, water, परिवहन",
    "6.8": "provincial universities, libraries", "6.11": "trade within the province", "6.16": "land management and records", "6.17": "mines",
    "6.19": "forests, water use, environment", "6.20": "agriculture, industry, trade, transport", "7.2": "supply and price control", "7.3": "preventive detention, peace and order",
    "7.11": "social security and employment", "7.13": "boundary rivers, waterways, environment", "7.14": "means of communication", "7.15": "industries, mines, infrastructure",
    "7.18": "tourism, water supply, sanitation", "7.22": "science and technology", "7.23": "inter-provincial forests and water use", "7.24": "land policy", "7.25": "employment and unemployment benefit",
    "8.1": "town police", "8.2": "cooperatives", "8.4": "local taxes and fees", "8.5": "local services", "8.6": "local statistics and records", "8.7": "local development projects",
    "8.8": "basic and secondary education", "8.9": "basic health and sanitation", "8.10": "local market, environment, biodiversity", "8.11": "local roads, irrigation", "8.17": "statistics of the unemployed",
    "8.19": "water supply, small hydropower", "8.20": "disaster management", "8.21": "watersheds, wildlife, mines and minerals", "8.22": "languages, cultures and fine arts",
    "9.1": "cooperatives", "9.2": "education, sports, newspapers", "9.3": "health", "9.5": "electricity, water supply, irrigation", "9.6": "service fees, royalty, tourism fee",
    "9.7": "forests, water uses, environment", "9.8": "mines and minerals", "9.9": "disaster management", "9.10": "social security", "9.11": "births, deaths, marriages, statistics", "9.12": "archaeology and museums",
    "9.13": "squatters management", "9.14": "royalty from natural resources", "9.15": "motor vehicle permits",
}


def read(name):
    return (HERE / name).read_text(encoding="utf-8").strip()


class Brief:
    def __init__(self, bead):
        self.bead, self.n = bead, NUMBER[bead]
        head, rest = read(f"{bead}.md").split("\n", 1)
        self.title = head.removeprefix("# ")
        self.body = rest.split(CUT)[0].strip()
        rec = re.search(r"\*\*Our recommendation:\*\* (.+)", self.body)
        conf = re.search(r"\*\*Confidence:\*\* ([^.]+)\.(.*)", self.body)
        self.rec, self.conf = rec and rec[1], conf and conf[1]
        if bead.startswith("laws-lean-dh0.7") and not (rec and conf):
            raise SystemExit(f"{bead}.md: needs 'Our recommendation' and 'Confidence' lines")
        if "## Questions for counsel" not in self.body:
            raise SystemExit(f"{bead}.md: no 'Questions for counsel'")


def sources():
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in read("SOURCES.md").splitlines() if l.startswith("| ")]
    return [{"doc": r[1], "url": r[2], "listing": r[3]} for r in rows[1:]]


def shown(url):
    """A link whose visible text is the address with its Nepali letters readable; the target stays exact."""
    text = re.sub(r"([_*\[\]])", r"\\\1", unquote(url, errors="strict").replace(" ", "%20"))
    return f"[{text}]({url})"


def weigh(text):
    """Give each table column a width in proportion to its content."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        if lines[i] == "| | |" or not (lines[i].startswith("|") and i + 1 < len(lines) and re.match(r"\|[-| ]+\|$", lines[i + 1])):
            out.append(lines[i])
            i += 1
            continue
        j = i
        while j < len(lines) and lines[j].startswith("|"):
            j += 1
        block = lines[i:j]
        cells = [[re.sub(r"\]\([^)]*\)|[*\[]", "", c.strip()) for c in l.strip("|").split("|")] for k, l in enumerate(block) if k != 1]
        cols = list(zip(*cells))
        # out of 100: first room for the longest word, then the rest in proportion to the text
        least = [min(28, 4 + 1.25 * max(len(w) for c in col for w in (re.split(r"[\s/]+", c) or [""]))) for col in cols]
        share = [sum(map(len, col)) for col in cols]
        spare = max(0, 100 - sum(least))
        weight = [a + spare * n / (sum(share) or 1) for a, n in zip(least, share)]
        total = sum(weight)
        out += [block[0], "|" + "|".join("-" * max(3, round(100 * w / total)) for w in weight) + "|", *block[2:]]
        i = j
    return "\n".join(out)


def tidy(text, mode):
    """Keep citations on one line, and make every list unmistakable to the Markdown reader."""
    text = re.sub(r"\b(ss?\.|Arts?\.|Articles?|[Ss]ections?|Rs|items?|[Pp]ages?|FY) (?=[\d०-९])", "\\1\u00a0", text)
    out, prev = [], ""
    for line in text.split("\n"):
        if quote := re.match(r"( *> )(\((?:\w+)\)|\d+\.) ", line):  # clause numbers in a quotation are text, not a list
            if re.match(r"\([a-d]\)", quote[2]) and prev.strip(" >"):
                out.append(quote[1].rstrip())
            line = quote[1] + (("\\" + quote[2]) if quote[2][0] == "(" else quote[2][:-1] + "\\.") + line[quote.end() - 1:]
        item = re.match(r"( *)(- |\d+\. |\((?:[a-z]|[ivx]+)\) )", line)
        starts = item and prev.strip() and not prev.startswith(" ") and not re.match(r" *(- |\d+\. |\([a-z]+\) )", prev)
        if starts and (item[2] in ("- ", "1. ", "(a) ") or prev.rstrip().endswith(":")):
            out.append("")
        if mode == "md" and item and item[2].startswith("("):  # Markdown on screen has no lettered lists
            line = "\n" + line.lstrip()
        out.append(line)
        prev = line
    return "\n".join(out)


class Packet:
    """One rendering: mode 'md' for reading on screen, 'docx' as pandoc input."""

    def __init__(self, mode):
        self.mode = mode
        self.briefs = {b: Brief(b) for _, _, ids in PARTS for b in ids}
        everything = "\n".join(b.body for b in self.briefs.values())
        self.sources = [s for s in sources() if s["url"] in everything]
        self.contents = []

    def heading(self, level, text, anchor, in_contents=False):
        if in_contents:
            self.contents.append((level, text, anchor))
        if self.mode == "md":
            return f'<a id="{anchor}"></a>\n\n{"#" * level} {text}\n'
        return f'{"#" * level} {text} {{#{anchor}}}\n'

    def page(self):
        return "\n\n---\n\n" if self.mode == "md" else '\n\n```{=openxml}\n<w:p><w:pPr><w:pStyle w:val="PageBreak"/></w:pPr><w:r><w:br w:type="page"/></w:r></w:p>\n```\n\n'

    def links(self, text):
        """Links between briefs become question numbers; official links gain their source number."""
        text = re.sub(r"\[[^\]]+\]\((laws-lean-[\w.-]+?)\.md\)", lambda m: f"[Question {NUMBER[m[1]]}](#q{NUMBER[m[1]]})", text)
        for k, s in enumerate(self.sources, 1):
            text = text.replace(f"]({s['url']})", f"]({s['url']}) ([source {k}](#s{k}))")
        if left := re.findall(r"laws-lean-dh[\w.]+", text):
            raise SystemExit(f"internal reference left in the packet: {left}")
        return text

    def question(self, b):
        out = [self.heading(2, f"Question {b.n}. {b.title}", f"q{b.n}", True)]
        sec = sub = 0
        for line in b.body.split("\n"):
            if line.startswith("### "):
                sub += 1
                out.append(self.heading(4, f"{b.n}.{sec}.{sub} {line[4:]}", f"q{b.n}s{sec}x{sub}"))
            elif line.startswith("## "):
                sec, sub = sec + 1, 0
                out.append(self.heading(3, f"{b.n}.{sec} {line[3:]}", f"q{b.n}s{sec}"))
                if line == "## Questions for counsel":
                    out.append("")
            elif line.startswith(("**Our recommendation:**", "**Confidence:**")) and self.mode == "docx":
                out.append(f'::: {{custom-style="Key Point"}}\n{line}\n:::')
            else:
                out.append(line)
        out.append("\n" + self.heading(3, f"{b.n}.{sec + 1} Your answer", f"q{b.n}s{sec + 1}"))
        out.append("| | |\n|-------------------------|---------------------------------------------------------------------------|\n"
                   "| **Answer** | |\n| **Provision, decision or practice relied on** | |\n| **Name and date** | |\n")
        return "\n".join(out)

    def summary(self):
        out = [self.heading(1, "Summary of the questions", "summary", True)]
        for letter, name, ids in PARTS:
            out.append(f"**Part {letter}. {name}**\n")
            if letter == "D":
                out.append("We make no recommendation on these.\n\n| No. | Question |\n|---|---|")
            else:
                out.append("| No. | Question | Our recommendation | Confidence |\n|---|---|---|---|")
            for bead in ids:
                b = self.briefs[bead]
                row = [f"[{b.n}](#q{b.n})", b.title] + ([] if letter == "D" else [b.rec, b.conf[0].upper() + b.conf[1:]])
                out.append("| " + " | ".join(row) + " |")
            out.append("")
        return "\n".join(out)

    def adopted(self):
        text = read("ADOPTED.md")
        keys = re.findall(r"<!-- (\S+) -->", text)
        signed = tomllib.loads((HERE.parent / "signoffs.toml").read_text(encoding="utf-8")).get("signoff", [])
        want = [s["id"].removeprefix("dispute:") for s in signed if s["id"].startswith("dispute:") and s["status"] != "rejected"]
        if sorted(keys) != sorted(want):
            raise SystemExit(f"ADOPTED.md and signoffs.toml differ: {set(keys) ^ set(want)}")
        head, rest = re.sub(r" ?<!-- \S+ -->", "", text).split("\n", 1)
        return self.heading(1, head[2:], "adopted", True) + rest.replace("\n## ", "\n### ")

    def index(self):
        def row(label, pattern, where):
            hits = [b.n for b in self.briefs.values() if (where is None or b.n in where) and re.search(pattern, b.body)]
            if not hits:
                raise SystemExit(f"index: nothing cites {label}")
            return f"| {label} | " + ", ".join(f"[{n}](#q{n})" for n in hits) + " |"

        out = [self.heading(1, "Index of provisions", "index", True), "The numbers are question numbers.\n",
               "### Constitution of Nepal, Articles\n", "| Provision | Questions |\n|---|---|"]
        out += [row(label, pat, None) for label, pat in CONSTITUTION]
        out += ["\n### Constitution of Nepal, Schedules 5 to 9\n", "| Item | Subject | Questions |\n|---|---|---|"]
        for s, (held, last) in SCHEDULES.items():
            for i in range(1, last + 1):
                pat = rf"(?<![\d./]){s}\.{i}(?![\d]|\.\d)|Schedule {s} item {i}\b"
                if not any(b.n in LISTS and re.search(pat, b.body) for b in self.briefs.values()):
                    continue
                cells = row(f"{s}.{i}", pat, LISTS).split(" | ")
                out.append(f"{cells[0]} ({held}) | {SUBJECT[f'{s}.{i}'][0].upper() + SUBJECT[f'{s}.{i}'][1:]} | {cells[1]}")
        for act, rows in ACTS:
            out += [f"\n### {act}\n", "| Provision | Questions |\n|---|---|"] + [row(*r) for r in rows]
        return "\n".join(out) + "\n"

    def source_list(self):
        out = [self.heading(1, "Sources", "sources", True),
               "The Nepali text is authoritative; the English texts are translations. There is no official English text of the\n"
               "Local Government Operation Act 2074.\n"]
        for k, s in enumerate(self.sources, 1):
            mark = f'<a id="s{k}"></a>**Source {k}.**' if self.mode == "md" else f"[**Source {k}.**]{{#s{k}}}"
            out.append(f"{mark} {s['doc']}\n\n- Document: {shown(s['url'])}" + (f"\n- Listing page: {shown(s['listing'])}" if s["listing"] != "—" else "") + "\n")
        return "\n".join(out)

    def references(self):
        return (self.heading(1, "Our reference numbers", "refs", True)
                + "\nAn earlier draft used these numbers. They still identify each question in our records.\n\n| Question | Our reference |\n|---|---|\n"
                + "\n".join(f"| [{n}](#q{n}) | {b} |" for b, n in NUMBER.items()) + "\n")

    def contents_md(self):
        return "# Contents\n\n" + "\n".join(f"{'  ' * (lv - 1)}- [{t}](#{a})" for lv, t, a in self.contents) + "\n"

    def contents_docx(self):  # pandoc prefixes its bookmark names with _
        """A Word contents field, already filled in, so that it also shows in Google Docs."""
        paras = []
        for k, (lv, t, a) in enumerate(self.contents):
            start = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
                     '<w:r><w:fldChar w:fldCharType="separate"/></w:r>') if k == 0 else ""
            end = '<w:r><w:fldChar w:fldCharType="end"/></w:r>' if k == len(self.contents) - 1 else ""
            paras.append(f'<w:p><w:pPr><w:pStyle w:val="TOC{lv}"/></w:pPr>{start}<w:hyperlink w:anchor="_{a}" w:history="1"><w:r><w:t>{escape(t)}</w:t></w:r></w:hyperlink>{end}</w:p>')
        return '```{=openxml}\n<w:p><w:pPr><w:pStyle w:val="TOCHeading"/></w:pPr><w:r><w:t>Contents</w:t></w:r></w:p>\n' + "\n".join(paras) + "\n```\n"

    def build(self):
        about = read("ABOUT.md").split("\n", 1)
        over = re.split(r"<!-- part (\w) -->", read("OVERVIEW.md"))
        intro = dict(zip(over[1::2], over[2::2]))
        head, rest = over[0].split("\n", 1)
        body = [self.heading(1, about[0][2:], "about", True) + about[1].replace("\n## ", "\n### "), self.page(),
                self.heading(1, head[2:], "overview", True) + rest, self.page(), self.summary()]
        for letter, name, ids in PARTS:
            body += [self.page(), self.heading(1, f"Part {letter}. {name}", f"part{letter.lower()}", True) + intro[letter].rstrip() + "\n\n**Questions in this part**\n"]
            body += [f"- [Question {NUMBER[b]}](#q{NUMBER[b]}). {self.briefs[b].title}" for b in ids]
            for b in ids:
                body += [self.page(), self.question(self.briefs[b])]
        for part in (self.adopted, self.index, self.source_list):
            body += [self.page(), part()]
        text = weigh(tidy(self.links("\n".join(body)), self.mode) + self.page() + self.references())
        count = f"{len(NUMBER)} questions on {SUBTITLE}"
        if self.mode == "md":
            return re.sub(r"\n{3,}", "\n\n", f"# {TITLE}\n\n{count}\n\nlaws-lean, {DATE}\n\n---\n\n{self.contents_md()}{self.page()}{text}\n")
        front = f'---\ntitle: "{TITLE}"\nsubtitle: "{count}"\nauthor: "laws-lean"\ndate: "{DATE}"\nlang: en-GB\n---\n'
        return front + self.page() + self.contents_docx() + self.page() + text + "\n"


# --- Word styling -----------------------------------------------------------------------------

INK, MUTED, LINE, TINT = "1F2A37", "5B6675", "C9D1DA", "F3F6F9"
FONT = '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Nirmala UI"/>'


def rpr(size, color=None, bold=False):
    return (f'<w:rPr>{"<w:b/><w:bCs/>" if bold else ""}' + (f'<w:color w:val="{color}"/>' if color else "")
            + f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr>')


def para(sid, name, ppr, run="", based="Normal", nxt=None):
    return (f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}"/>' + (f'<w:basedOn w:val="{based}"/>' if based else "")
            + (f'<w:next w:val="{nxt}"/>' if nxt else "") + f"<w:qFormat/><w:pPr>{ppr}</w:pPr>{run}</w:style>")


def heading_style(n, size, before, after, color):
    return para(f"Heading{n}", f"heading {n}", f'<w:keepNext/><w:keepLines/><w:spacing w:before="{before}" w:after="{after}" w:line="252" w:lineRule="auto"/><w:outlineLvl w:val="{n - 1}"/>',
                rpr(size, color, True), nxt="BodyText")


STYLES = {
    "BodyText": para("BodyText", "Body Text", '<w:spacing w:before="0" w:after="130"/>'),
    "FirstParagraph": para("FirstParagraph", "First Paragraph", "", based="BodyText", nxt="BodyText"),
    "Compact": para("Compact", "Compact", '<w:spacing w:before="0" w:after="60"/>', based="BodyText"),
    "Title": para("Title", "Title", '<w:spacing w:before="3600" w:after="160" w:line="240" w:lineRule="auto"/>', rpr(64, INK, True), nxt="Subtitle"),
    "Subtitle": para("Subtitle", "Subtitle", f'<w:pBdr><w:bottom w:val="single" w:sz="8" w:space="14" w:color="{LINE}"/></w:pBdr><w:spacing w:before="0" w:after="320"/>', rpr(30, MUTED)),
    "Author": para("Author", "Author", '<w:spacing w:before="0" w:after="40"/>', rpr(24, INK, True)),
    "Date": para("Date", "Date", '<w:spacing w:before="0" w:after="0"/>', rpr(24, MUTED)),
    "Heading1": heading_style(1, 36, 0, 200, INK),
    "Heading2": heading_style(2, 30, 0, 200, INK),
    "Heading3": heading_style(3, 24, 320, 100, INK),
    "Heading4": heading_style(4, 21, 220, 80, MUTED),
    "BlockText": para("BlockText", "Block Text", f'<w:pBdr><w:left w:val="single" w:sz="18" w:space="10" w:color="{LINE}"/></w:pBdr><w:spacing w:before="0" w:after="100"/><w:ind w:left="400" w:right="300"/>', based="BodyText"),
    "TOCHeading": para("TOCHeading", "TOC Heading", '<w:spacing w:before="0" w:after="200"/>', rpr(36, INK, True)),
    "TOC1": para("TOC1", "toc 1", '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9630"/></w:tabs><w:spacing w:before="130" w:after="40"/>', rpr(22, INK, True)),
    "TOC2": para("TOC2", "toc 2", '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9630"/></w:tabs><w:spacing w:before="0" w:after="40"/><w:ind w:left="300"/>', rpr(21, INK)),
    "KeyPoint": para("KeyPoint", "Key Point", f'<w:pBdr><w:left w:val="single" w:sz="24" w:space="8" w:color="{INK}"/></w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="{TINT}"/><w:spacing w:before="0" w:after="0"/><w:ind w:left="200"/>'),
    "TableText": para("TableText", "Table Text", '<w:spacing w:before="40" w:after="40" w:line="247" w:lineRule="auto"/>', rpr(18)),
    "PageBreak": para("PageBreak", "Page Break", '<w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>', rpr(2)),
    "Footer": para("Footer", "footer", '<w:tabs><w:tab w:val="right" w:pos="9630"/></w:tabs><w:spacing w:before="0" w:after="0"/>', rpr(17, MUTED)),
    "Hyperlink": '<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/><w:rPr><w:color w:val="1F5FA8"/></w:rPr></w:style>',
}
DEFAULTS = (f'<w:docDefaults><w:rPrDefault><w:rPr>{FONT}<w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="en-GB" w:eastAsia="en-GB" w:bidi="ne-NP"/></w:rPr></w:rPrDefault>'
            '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>')
NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'


def field(code):
    return (f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> {code} </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>')


FOOTER = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {NS}><w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr><w:r><w:t>{TITLE}, {DATE}</w:t></w:r>'
          f'<w:r><w:tab/></w:r><w:r><w:t xml:space="preserve">Page </w:t></w:r>{field("PAGE")}</w:p></w:ftr>')
SECTION = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/><w:pgSz w:w="11906" w:h="16838"/>'
           '<w:pgMar w:top="1300" w:right="1138" w:bottom="1200" w:left="1138" w:header="600" w:footer="560" w:gutter="0"/><w:titlePg/></w:sectPr>')


def table(m):
    t = m[0]
    t = re.sub(r'<w:pStyle w:val="(?:Compact|BodyText|FirstParagraph)"\s*/>', '<w:pStyle w:val="TableText"/>', t)
    edge = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="{LINE}"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    extra = f'<w:tblBorders>{edge}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="30" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:bottom w:w="30" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar>'
    t = re.sub(r"<w:tblBorders>.*?</w:tblBorders>|<w:tblLayout[^>]*/>|<w:tblW [^>]*/>|<w:jc [^>]*/>", "", t, flags=re.S)
    # absolute widths, because Google Docs and Word both respect them
    cols = [int(x) for x in re.findall(r'<w:gridCol w:w="(\d+)"', t)]
    wide = [round(9630 * c / sum(cols)) for c in cols]
    grid = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in wide) + "</w:tblGrid>"
    t = re.sub(r"<w:tblGrid>.*?</w:tblGrid>", grid, t, flags=re.S)
    look = re.search(r"<w:tblLook[^>]*/>", t)
    style = '<w:tblStyle w:val="Table"/>'
    t = re.sub(r"<w:tblPr>.*?</w:tblPr>", f'<w:tblPr>{style}<w:tblW w:w="{sum(wide)}" w:type="dxa"/>{extra}{look[0] if look else ""}</w:tblPr>', t, flags=re.S)
    answer = "Name and date" in t
    rows = []
    for r in re.findall(r"<w:tr\b.*?</w:tr>", t, flags=re.S):
        header = "<w:tblHeader" in r
        if answer and header:
            continue
        label = re.sub(r"<[^>]+>", "", r).strip()
        height = {"Answer": 3400, "Provision, decision or practice relied on": 1500, "Name and date": 560}.get(label) if answer else None
        k = iter(range(len(wide)))

        def cell(c):
            i = next(k)
            shade = f'<w:shd w:val="clear" w:color="auto" w:fill="{TINT}"/>' if header or (answer and i == 0) else ""
            inner = re.sub(r"^<w:tc>\s*(<w:tcPr>.*?</w:tcPr>|<w:tcPr\s*/>)?|</w:tc>$", "", c[0], flags=re.S)
            if header:
                inner = re.sub(r"<w:r>\s*(<w:rPr>)?", lambda m: "<w:r><w:rPr><w:b/><w:bCs/>" + ("" if m[1] else "</w:rPr>"), inner)
            if header or (answer and label != "Name and date"):  # a heading, its table's first rows and the answer box stay on one page
                inner = re.sub(r'(<w:pStyle w:val="TableText"/>)', r"\1<w:keepNext/>", inner)
            return f'<w:tc><w:tcPr><w:tcW w:w="{wide[i]}" w:type="dxa"/>{shade}</w:tcPr>{inner}</w:tc>'

        inner = "".join(cell(c) for c in re.finditer(r"<w:tc>.*?</w:tc>", r, flags=re.S))
        pr = "<w:trPr><w:cantSplit/>" + (f'<w:trHeight w:val="{height}" w:hRule="atLeast"/>' if height else "") + ("<w:tblHeader/>" if header else "") + "</w:trPr>"
        rows.append(f"<w:tr>{pr}{inner}</w:tr>")
    start = t[: t.index("<w:tr")]
    return start + "".join(rows) + '</w:tbl><w:p><w:pPr><w:spacing w:before="0" w:after="60"/></w:pPr></w:p>'


def polish(path):
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    styles = files["word/styles.xml"].decode()
    styles = re.sub(r"<w:docDefaults>.*?</w:docDefaults>", lambda _: DEFAULTS, styles, flags=re.S)
    for sid, xml in STYLES.items():
        styles = re.sub(rf'<w:style [^>]*w:styleId="{sid}".*?</w:style>', "", styles, flags=re.S)
        styles = styles.replace("</w:styles>", xml + "</w:styles>")
    files["word/styles.xml"] = styles.encode()
    doc = files["word/document.xml"].decode()
    doc = re.sub(r"<w:tbl>.*?</w:tbl>", table, doc, flags=re.S)
    doc, n = re.subn(r"<w:sectPr\b.*?</w:sectPr>|<w:sectPr\s*/>", SECTION, doc, flags=re.S)
    if n != 1:
        raise SystemExit(f"expected one section, found {n}")
    files["word/document.xml"] = doc.encode()
    files["word/footer1.xml"] = FOOTER.encode()
    num = files["word/numbering.xml"].decode()
    # plain bullets in the body font: Google's viewer shows Word's Symbol bullets as empty boxes
    num = re.sub(r'<w:lvlText w:val="(?:\uf0b7|o|\uf0a7)"\s*/>(.*?)<w:rPr>.*?</w:rPr>',
                 '<w:lvlText w:val="•"/>\\1<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri" w:hint="default"/></w:rPr>', num, flags=re.S)
    files["word/numbering.xml"] = num.replace('w:left="720"', 'w:left="440"').replace('w:left="1440"', 'w:left="860"').encode()
    rel = files["word/_rels/document.xml.rels"].decode()
    files["word/_rels/document.xml.rels"] = rel.replace("</Relationships>", '<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Id="rIdFooter" Target="footer1.xml"/></Relationships>').encode()
    types = files["[Content_Types].xml"].decode()
    files["[Content_Types].xml"] = types.replace("</Types>", '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>').encode()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)


def main():
    out = HERE / "lawyer-packet.md"
    out.write_text(Packet("md").build(), encoding="utf-8")
    print(f"wrote {out} ({len(NUMBER)} questions)")
    if not shutil.which("pandoc"):
        print("pandoc not found: no .docx written")
        return
    docx = out.with_suffix(".docx")
    subprocess.run(["pandoc", "--from=markdown", "-o", str(docx)],
                   input=Packet("docx").build(), text=True, check=True, timeout=120)
    polish(docx)
    print(f"wrote {docx}")


if __name__ == "__main__":
    main()
