"""Build the packet every pilot arm is encoded from (protocol section 7).

    python3 build_packet.py            # write arms/packet/ and arms/packet-fy2083-84/
    python3 build_packet.py --check    # say whether arms/packet/ is current

The packet holds FY 2082/83 material only. The FY 2083/84 text, cases and reading are released
after every arm has frozen its FY 2082/83 encoding (the amendment test), so nothing here may
name them. The build fails if any FY 2083/84 trace is left.

The `clauses/` folders hold full clause text from the local corpus. They are built here and not
committed (docs/decisions/2026-12-15-raw-corpus-hosting.md); building them needs the corpus.
"""
import json
import re
import shutil
import sys
import tempfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = PILOT.parents[1]
OUT = HERE / "packet"
CORPUS = ROOT / "data/corpus/np"

# (output file, corpus file, clause-id pattern)
CLAUSES = [
    ("clauses/C-constitution.ne.jsonl", "constitution/constitution-of-nepal-2072/ne.jsonl", r"^(art57|art58|sch[5-9])(\.|$)"),
    ("clauses/C-constitution.en.jsonl", "constitution/constitution-of-nepal-2072/en.jsonl", r"^(art57|art58|sch[5-9])(\.|$)"),
    ("clauses/C-lgoa-s11.ne.jsonl", "acts/local-government-operation-act-2074/ne.jsonl", r"^s11(\.|$)"),
    ("clauses/F1-igfa.ne.jsonl", "acts/np-igfa-2074/ne.jsonl", r"^(s5|s6|s6a|s7|sch4)(\.|$)"),
    ("clauses/F2-ita-sch1.fy2082-83.ne.jsonl", "acts/np-income-tax-act-2058/ne.fy2082-83.jsonl", r"^sch1\.1(\.|$)"),
]
CASES = ["c-matters.jsonl", "c-functions.jsonl", "c-laws.jsonl", "f1.jsonl", "f2.fy2082-83.jsonl",
         "f2.random-incomes.txt"]
COPIED = [(HERE / "BRIEF.md", "BRIEF.md"), (PILOT / "reference/matters.json", "matters.json")]
LEAK = re.compile(r"2083|fy2083")
# Lines that may name FY 2083/84 because they only say it is withheld or comes later.
WITHHELD = ("is withheld until every arm freezes", "released after every arm freezes", "the 2083 Finance Ordinance",
            "| F2g |", "**Amendment test:**", "F2g, which needs FY 2083/84")


def interpretation():
    """interpretation.md without FY 2083/84: its entries, clause IDs and every sentence naming it."""
    out, skip = [], False
    for line in (PILOT / "reference/interpretation.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            skip = line.startswith("### fy2083-84:")
            if line.startswith("## 5. F2"):
                line = "## 5. F2 — Income Tax Act 2058, Schedule 1 §1: FY 2082/83"
        if skip:
            continue
        if LEAK.search(line):
            line = re.sub(r",? ?fy2083-84:[\w.]+", "", line)
            line = line.replace("(`fy2082-83:` / `fy2083-84:`)", "(`fy2082-83:`)")
            line = line.replace("(16), (16a) and, from FY 2083/84, (16b) reduce", "(16) and (16a) reduce")
            if LEAK.search(line):  # drop whole sentences or bracketed asides that still name it
                line = re.sub(r"\s*\([^()]*(2083|fy2083)[^()]*\)", "", line)
                parts = re.split(r"(?<=[.;])\s+", line)
                line = " ".join(p for p in parts if not LEAK.search(p))
                if not line.strip() or line.strip() in ("-", "- Reading:"):
                    continue
        out.append(line)
    return "\n".join(out) + "\n"


def as_handed_out(protocol: str) -> str:
    """The protocol as the arms received it: amendments made after the arms ran (2 onwards) are left out."""
    head, sep, tail = protocol.partition("\n## Amendments\n")
    return head + sep + re.split(r"\n(?=2\. \*\*)", tail)[0].rstrip("\n") + "\n" if sep else protocol


def faults():
    """The seeded faults as edits only: which property should catch each, and which cases it
    changes, stay out of the packet so that detection is blind."""
    rows = tomllib.loads((PILOT / "cases/faults.toml").read_text(encoding="utf-8"))["fault"]
    out = ["# Seeded faults (protocol section 6). Apply each only after your FY 2082/83 encoding is frozen;",
           "# see BRIEF.md, phase 2. Each is an edit to the source text: re-encode the edited text.", ""]
    for f in rows:
        out += ["[[fault]]"] + [f"{k} = {json.dumps(f[k], ensure_ascii=False)}" for k in ("id", "slice", "clause", "edit", "find", "replace") if k in f] + [""]
    return "\n".join(out)


def protocol():
    s = (ROOT / "docs/decisions/2026-12-15-method-pilot-protocol.md").read_text(encoding="utf-8")
    s = re.sub(r"## Prior from outside research\n.*?\n(?=## )", "", s, flags=re.S)  # not given to the arms
    s = as_handed_out(s)
    keep = []
    for line in s.splitlines():
        if LEAK.search(line):
            if line.startswith("| FY 2083/84"):
                keep.append("| FY 2083/84 | released after every arm freezes its FY 2082/83 encoding | |")
                continue
            line = re.sub(r"\s*\([^()]*2083[^()]*\)", "", line)
            line = re.sub(r";? ?Finance Act 2083[^|]*", "", line)
        keep.append(line)
    return "\n".join(keep) + "\n"


def build(dest: Path):
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "clauses").mkdir(parents=True)
    (dest / "cases").mkdir()
    for out, src, pat in CLAUSES:
        rx = re.compile(pat)
        rows = [l for l in (CORPUS / src).read_text(encoding="utf-8").splitlines()
                if rx.search(json.loads(l)["id"])]
        assert rows, out
        (dest / out).write_text("\n".join(rows) + "\n", encoding="utf-8")
    for f in CASES:
        shutil.copyfile(PILOT / "cases" / f, dest / "cases" / f)
    (dest / "cases/faults.toml").write_text(faults(), encoding="utf-8")
    for src, name in COPIED:
        shutil.copyfile(src, dest / name)
    (dest / "interpretation.md").write_text(interpretation(), encoding="utf-8")
    (dest / "protocol.md").write_text(protocol(), encoding="utf-8")
    leaks = [f"{p.relative_to(dest)}:{i}" for p in sorted(dest.rglob("*")) if p.is_file()
             if p.suffix != ".txt"
             for i, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
             if LEAK.search(l) and not any(w in l for w in WITHHELD)]
    if leaks:
        sys.exit("FY 2083/84 traces left in the packet:\n  " + "\n  ".join(leaks))


AMEND_OUT = HERE / "packet-fy2083-84"


def build_amendment(dest: Path):
    """The FY 2083/84 release, given to each arm after it froze its FY 2082/83 encoding."""
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "clauses").mkdir(parents=True)
    (dest / "cases").mkdir()
    rx = re.compile(r"^sch1\.1(\.|$)")
    src = CORPUS / "acts/np-income-tax-act-2058/ne.fy2083-84.jsonl"
    rows = [l for l in src.read_text(encoding="utf-8").splitlines() if rx.search(json.loads(l)["id"])]
    (dest / "clauses/F2-ita-sch1.fy2083-84.ne.jsonl").write_text("\n".join(rows) + "\n", encoding="utf-8")
    shutil.copyfile(PILOT / "cases/f2.fy2083-84.jsonl", dest / "cases/f2.fy2083-84.jsonl")
    shutil.copyfile(PILOT / "reference/interpretation.md", dest / "interpretation.md")
    shutil.copyfile(HERE / "AMENDMENT.md", dest / "AMENDMENT.md")
    s = (ROOT / "docs/decisions/2026-12-15-method-pilot-protocol.md").read_text(encoding="utf-8")
    s = re.sub(r"## Prior from outside research\n.*?\n(?=## )", "", s, flags=re.S)  # not given to the arms
    s = as_handed_out(s)
    (dest / "protocol.md").write_text(s, encoding="utf-8")


def same(a: Path, b: Path):
    fa = sorted(p.relative_to(a) for p in a.rglob("*") if p.is_file())
    fb = sorted(p.relative_to(b) for p in b.rglob("*") if p.is_file()) if b.exists() else []
    return fa == fb and all((a / f).read_bytes() == (b / f).read_bytes() for f in fa)


if __name__ == "__main__":
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as t:
            build(Path(t) / "p")
            build_amendment(Path(t) / "a")
            ok = same(Path(t) / "p", OUT) and same(Path(t) / "a", AMEND_OUT)
        print("up to date" if ok else "out of date: run build_packet.py")
        sys.exit(0 if ok else 1)
    build(OUT)
    build_amendment(AMEND_OUT)
    n = sum(1 for p in OUT.rglob("*") if p.is_file())
    print(f"wrote {OUT} ({n} files)")
