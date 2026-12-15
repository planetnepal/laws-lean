"""Measure `repair` against ground truth: the Law Commission Constitution PDF (garbled) versus the
clean MoLJPA text of the same Constitution (data/corpus/np/constitution/.../ne.jsonl).

Both are cut into units (articles; Schedules 5-9), the PDF lines are aligned to the clean text by
edit distance, and character error rate (edit distance / clean length, spaces ignored) and word
accuracy are computed. A split by article/schedule number parity keeps training and test apart: the
repair model (n-gram + word list) is built from one half and scored on the other.

Run: python -m app.corpus.repair_eval [--raw DIR]
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from . import common
from .acts import read_pdf_lines
from .common import ascii_digits
from .repair import PUNCT_LEAD, PUNCT_TRAIL, Model, repair

PDF = "constitution-of-nepal-2072/ne-lawcommission-unicode-bhadra-2081.pdf"
CLEAN = common.CORPUS / "constitution/constitution-of-nepal-2072/ne.jsonl"
PILOT = [f"art{n}" for n in (57, 58, 59, 60)] + [f"sch{n}" for n in (5, 6, 7, 8, 9)]
SKIP = {"sch1", "sch2", "sch3", "sch4"}   # emblem, flag and oath text: no comparable line structure


def _strip_markers(lines: list[str]) -> list[str]:
    out = []
    for ln in lines:
        ln = re.sub(r"^\s*\([^)]{1,6}\)\s*", "", ln)
        ln = re.sub(r"^\s*[०-९]+\s*\.\s*", "", ln)
        out.append(ln)
    return out


def pdf_units(pdf: Path) -> dict[str, list[str]]:
    """Garbled lines per article (art1..art308) and per schedule (sch5..sch9)."""
    lines = [ln for _, ln in read_pdf_lines(pdf)]
    segs: dict[int, list[str]] = {}
    cur, exp, started = None, 1, False
    for ln in lines:
        if not started:
            started = bool(re.match(r"^भाग\s*[–-]\s*१", ln))
            continue
        m = re.match(r"^([०-९]+)\s*\.?\s*(.*)$", ln)
        if m and int(ascii_digits(m.group(1))) == exp:
            cur, exp = exp, exp + 1
            segs[cur] = [m.group(2)]
        elif cur is not None:
            segs[cur].append(ln)
    units = {f"art{n}": v for n, v in segs.items() if n != 308}
    last = segs.get(308, [])
    marks = [(i, int(ascii_digits(re.search(r"([०-९]+)", ln).group(1))))
             for i, ln in enumerate(last) if re.match(r"^अनुसूची\s*[–-]\s*[०-९]+", ln)]
    units["art308"] = last[: marks[0][0]] if marks else last
    for j, (i, n) in enumerate(marks):
        e = marks[j + 1][0] if j + 1 < len(marks) else len(last)
        units[f"sch{n}"] = last[i + 1: e]
    return units


def clean_units(path: Path = CLEAN) -> dict[str, str]:
    acc: dict[str, list[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        m = re.match(r"(art|sch)(\d+)(\.|$)", r["id"])
        if m:
            acc.setdefault(m.group(1) + m.group(2), []).extend(x for x in (r["heading"], r["text"]) if x)
    return {k: " ".join(v) for k, v in acc.items()}


def pairs(raw_dir: Path) -> dict[str, tuple[str, str]]:
    raw = pdf_units(raw_dir / PDF)
    clean = clean_units()
    return {k: (" ".join(_strip_markers(raw[k])), clean[k]) for k in clean if k in raw and k not in SKIP}


def number(key: str) -> int:
    return int(re.sub(r"\D", "", key))


def split(keys) -> tuple[list[str], list[str]]:
    """(training, held-out): even numbers train, odd numbers are held out."""
    keys = sorted(keys, key=lambda k: (k[:3], number(k)))
    return [k for k in keys if number(k) % 2 == 0], [k for k in keys if number(k) % 2 == 1]


def align(a: str, b: str):
    """Semi-global banded alignment of garbled `a` (free trailing text) to clean `b`.
    Returns (ops, cost); ops are (a_char | None, b_char | None)."""
    n, m = len(a), len(b)
    w = max(60, int(0.25 * m), abs(n - m) + 30)
    inf = 10 ** 9
    rows: list[dict[int, int]] = [{j: j for j in range(min(m, w) + 1)}]
    ptrs: list[dict[int, str]] = [{}]
    for i in range(1, n + 1):
        prev, cur, ptr = rows[-1], {}, {}
        for j in range(max(0, i - w), min(m, i + w) + 1):
            best, op = inf, None
            if j > 0 and (j - 1) in prev and prev[j - 1] + (a[i - 1] != b[j - 1]) < best:
                best, op = prev[j - 1] + (a[i - 1] != b[j - 1]), "s"
            if j in prev and prev[j] + 1 < best:
                best, op = prev[j] + 1, "d"
            if j > 0 and (j - 1) in cur and cur[j - 1] + 1 < best:
                best, op = cur[j - 1] + 1, "i"
            if op:
                cur[j], ptr[j] = best, op
        rows.append(cur)
        ptrs.append(ptr)
    end = min((i for i in range(n + 1) if m in rows[i]), key=lambda i: rows[i][m])
    i, j, ops = end, m, []
    while i > 0 or j > 0:
        op = "d" if j == 0 else ("i" if i == 0 else ptrs[i].get(j, "i"))
        if op == "s":
            ops.append((a[i - 1], b[j - 1])); i -= 1; j -= 1
        elif op == "d":
            ops.append((a[i - 1], None)); i -= 1
        else:
            ops.append((None, b[j - 1])); j -= 1
    return ops[::-1], rows[end][m]


def word_pairs(a: str, b: str) -> list[tuple[str, str]]:
    ops, _ = align(re.sub(r"\s+", " ", a).strip(), re.sub(r"\s+", " ", b).strip())
    out, ra, cb = [], "", ""
    for x, y in ops:
        if x == " " and y == " ":
            out.append((ra, cb)); ra = cb = ""
        else:
            ra += x or ""; cb += y or ""
    return out + [(ra, cb)]


def _core(w: str) -> str:
    return w.strip(PUNCT_LEAD + PUNCT_TRAIL)


def score(units: dict[str, tuple[str, str]], model: Model, keys: list[str]) -> dict:
    """CER of raw and repaired text, and word accuracy of raw and repaired text, over `keys`."""
    r_err = f_err = chars = 0
    r_ok = f_ok = words = 0
    for k in keys:
        raw, clean = units[k]
        fixed = repair(raw, model)
        b = re.sub(r"\s+", "", clean)
        chars += len(b)
        r_err += align(re.sub(r"\s+", "", raw), b)[1]
        f_err += align(re.sub(r"\s+", "", fixed), b)[1]
        for (ra, cb), (fa, cb2) in zip(word_pairs(raw, clean), word_pairs(fixed, clean)):
            if not _core(cb):
                continue
            words += 1
            r_ok += _core(ra) == _core(cb)
            f_ok += _core(fa) == _core(cb2)
    return {"units": len(keys), "chars": chars, "cer_raw": r_err / chars, "cer_repaired": f_err / chars,
            "words": words, "wacc_raw": r_ok / words, "wacc_repaired": f_ok / words}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(common.RAW))
    args = ap.parse_args()
    units = pairs(Path(args.raw))
    train, held = split(units)
    texts = lambda ks: [units[k][1] for k in ks]
    res = {
        "held-out (train even, test odd)": score(units, Model(texts(train)), held),
        "held-out, pilot only": score(units, Model(texts(train)), [k for k in held if k in PILOT]),
        "swapped (train odd, test even)": score(units, Model(texts(held)), train),
        "pilot, cross-fitted": None,
    }
    a = score(units, Model(texts(train)), [k for k in held if k in PILOT])
    b = score(units, Model(texts(held)), [k for k in train if k in PILOT])
    n, m = a["chars"], b["chars"]
    w, v = a["words"], b["words"]
    res["pilot, cross-fitted"] = {
        "units": a["units"] + b["units"], "chars": n + m,
        "cer_raw": (a["cer_raw"] * n + b["cer_raw"] * m) / (n + m),
        "cer_repaired": (a["cer_repaired"] * n + b["cer_repaired"] * m) / (n + m),
        "words": w + v,
        "wacc_raw": (a["wacc_raw"] * w + b["wacc_raw"] * v) / (w + v),
        "wacc_repaired": (a["wacc_repaired"] * w + b["wacc_repaired"] * v) / (w + v)}
    for name, r in res.items():
        print(f"{name}: {r['units']} units, {r['chars']} chars, {r['words']} words | "
              f"CER raw {r['cer_raw']:.4f} repaired {r['cer_repaired']:.4f} | "
              f"word accuracy raw {r['wacc_raw']:.4f} repaired {r['wacc_repaired']:.4f}")


if __name__ == "__main__":
    main()
