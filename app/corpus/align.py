"""Align Nepali and English clauses of a document and flag pairs for a human translation reviewer.

Output records hold IDs, flags and short notes only, never clause text.

    python -m app.corpus.align [--corpus DIR] [--out DIR]
"""

from __future__ import annotations

import argparse
import json
import re
import tomllib
from collections import Counter
from pathlib import Path

from app.corpus import common

KNOWN = Path(__file__).with_name("align_known.toml")
OUT = common.CORPUS / "align"
DOCS = [("constitution", "constitution-of-nepal-2072"),
        ("acts", "federal-province-local-coordination-act-2077")]
PILOT_PREFIXES = ["art57", "art58", "art59", "art60", "art134", "art136",
                  "sch5", "sch6", "sch7", "sch8", "sch9"]
PILOT_DOCS = {"federal-province-local-coordination-act-2077"}
FLAGS = ["garbled-ne", "known-difference", "length-outlier", "numbers-differ", "refs-differ",
         "version-differs"]

_NE_WORDS = ("शून्य एक दुई तीन चार पाँच छ सात आठ नौ दश एघार बाह्र तेह्र चौध पन्ध्र सोह्र सत्र अठार उन्नाइस बीस "
             "एक्काइस बाइस तेइस चौबीस पच्चीस छब्बीस सत्ताइस अठ्ठाइस उनन्तीस तीस एकतीस बत्तीस तेत्तीस चौंतीस पैंतीस "
             "छत्तीस सैंतीस अठतीस उनचालीस चालीस एकचालीस बयालीस त्रिचालीस चवालीस पैंतालीस छयालीस सतचालीस अठचालीस "
             "उनपचास पचास एकाउन्न बाउन्न त्रिपन्न चौवन्न पचपन्न छपन्न सन्ताउन्न अन्ठाउन्न उनसाठी साठी एकसट्ठी बैसट्ठी "
             "त्रिसट्ठी चौसट्ठी पैंसट्ठी छैसट्ठी सतसट्ठी अठसट्ठी उनन्सत्तरी सत्तरी एकहत्तर बहत्तर त्रिहत्तर चौहत्तर "
             "पचहत्तर छयहत्तर सतहत्तर अठहत्तर उनासी असी एकासी बयासी त्रियासी चौरासी पचासी छयासी सतासी अठासी "
             "उनान्नब्बे नब्बे एकानब्बे बयानब्बे त्रियानब्बे चौरानब्बे पन्चानब्बे छयानब्बे सन्तानब्बे अन्ठानब्बे "
             "उनान्सय सय").split()
# Spelling variants seen in the official text.
_NE_VARIANTS = {"पैंतालिस": 45, "पैतालीस": 45, "पैंसठ्ठी": 65, "पैंसट्ठी": 65, "पैसट्ठी": 65, "पैसठ्ठी": 65,
                "उनान्साठी": 59, "उनसाठ्ठी": 59, "पैतीस": 35, "सत्ताईस": 27, "अठ्ठाईस": 28, "अठाइस": 28,
                "पच्चीस": 25, "पच्चिस": 25, "छब्बिस": 26, "उन्चालीस": 39, "उनन्चालीस": 39, "उनान्चालीस": 39,
                "उनान्पचास": 49, "उनान्सत्तरी": 69, "उनन्सय": 99, "उनानब्बे": 89, "चौबिस": 24, "बाईस": 22,
                "तेईस": 23, "उन्नाईस": 19, "बीस": 20, "विस": 20, "सोह्र": 16, "पन्ध्र": 15}
# "एक" and "one" are left out on both sides: they are also the article and the pronoun.
# "छ" (six) is also the common verb "is": it counts only before a unit word (see _SIX_UNITS).


def fold(w: str) -> str:
    """Fold spelling variation: chandrabindu to anusvara, long vowels to short, drop ZWJ/ZWNJ."""
    return (w.replace("\u200d", "").replace("\u200c", "").replace("ँ", "ं").replace("ी", "ि")
            .replace("ू", "ु").replace("ट्ट", "ठ्ठ").replace("ाइ", "ाई"))


NE_NUMBER_WORDS = {fold(w): i for i, w in enumerate(_NE_WORDS) if w not in ("छ", "एक", "शून्य")}
NE_NUMBER_WORDS.update({fold(w): v for w, v in _NE_VARIANTS.items()})
NE_NUMBER_WORDS[fold("त्रिसठ्ठी")] = 63
NE_NUMBER_WORDS[fold("सय")] = 100
NE_NUMBER_WORDS[fold("दोब्बर")] = 2
NE_BIG = {fold(w): v for w, v in {"लाख": "lakh", "करोड": "crore", "प्रतिशत": "percent", "फिसदी": "percent",
                                  "फीसदी": "percent"}.items()}
NE_SUFFIXES = ("", "वटा", "ओटा", "जना", "वटै", "औं", "मा", "भन्दा", "को", "का", "बाट", "लाई", "भित्र", "सम्म",
               "दिन", "तिहाई", "पटक", "भन्दाबढी")
_SIX_UNITS = tuple(fold(w) for w in ("महिना", "महीना", "वर्ष", "दिन", "जना", "वटा", "ओटा", "सय", "प्रतिशत",
                                     "घण्टा", "पटक", "सदस्य"))

_EN_UNITS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen " \
            "sixteen seventeen eighteen nineteen".split()
_EN_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
            "eighty": 80, "ninety": 90}
EN_UNITS = {w: i for i, w in enumerate(_EN_UNITS)}
EN_BIG = {"lakh": "lakh", "lakhs": "lakh", "crore": "crore", "crores": "crore", "hundred": 100}


def numbers(text: str, lang: str, words: bool = True) -> Counter:
    """Multiset of number tokens: digits (Nepali digits converted), number words, lakh/crore/percent.

    Digits are ints as strings, words are mapped to the same strings, so "पन्ध्र" and "15" and "fifteen"
    count alike. `words=False` counts digits only (used for garbled text where words are mangled)."""
    out: Counter = Counter()
    t = common.ascii_digits(text)
    t = re.sub(r"(?<=\d),(?=\d)", "", t)
    for m in re.findall(r"\d+(?:\.\d+)?", t):
        out[str(int(m)) if m.isdigit() else m] += 1
    if lang == "ne" and words:
        toks = [fold(x) for x in re.findall(r"[\u0900-\u097F\u200c\u200d]+", t)]
        for j, tok in enumerate(toks):
            if tok == "छ" and j + 1 < len(toks) and toks[j + 1].startswith(_SIX_UNITS):
                out["6"] += 1
                continue
            for suf in NE_SUFFIXES:
                if suf and not tok.endswith(fold(suf)):
                    continue
                stem = tok[: len(tok) - len(fold(suf))]
                if stem in NE_NUMBER_WORDS:
                    out[str(NE_NUMBER_WORDS[stem])] += 1
                    break
                if stem in NE_BIG:
                    out[NE_BIG[stem]] += 1
                    break
    if lang == "en" and words:
        toks = re.findall(r"[a-z]+", t.lower())
        i = 0
        while i < len(toks):
            w = toks[i]
            if w in _EN_TENS:
                n = _EN_TENS[w]
                if i + 1 < len(toks) and toks[i + 1] in EN_UNITS and 1 <= EN_UNITS[toks[i + 1]] <= 9:
                    n += EN_UNITS[toks[i + 1]]
                    i += 1
                out[str(n)] += 1
            elif w in EN_UNITS and w not in ("one", "zero"):
                out[str(EN_UNITS[w])] += 1
            elif w in ("twice", "thrice"):
                out["2" if w == "twice" else "3"] += 1
            elif w in EN_BIG:
                v = EN_BIG[w]
                out[str(v) if isinstance(v, int) else v] += 1
            elif w in ("percent", "percentage"):
                out["percent"] += 1
            elif w == "per" and toks[i + 1:i + 2] == ["cent"]:
                out["percent"] += 1
                i += 1
            i += 1
    if "%" in t:
        out["percent"] += t.count("%")
    return out


def percentile(sorted_vals: list[float], p: float) -> float:
    """Linear-interpolated percentile of an ascending list, p in 0..100."""
    if not sorted_vals:
        raise ValueError("empty")
    k = (len(sorted_vals) - 1) * p / 100
    lo = int(k)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def ratio_band(ratios: list[float]) -> tuple[float, float] | None:
    """The 1st to 99th percentile band of the en/ne length ratios; None when too few to judge."""
    if len(ratios) < 20:
        return None
    s = sorted(ratios)
    return percentile(s, 1), percentile(s, 99)


def covers(ids: list[str], cid: str) -> bool:
    return any(cid == i or cid.startswith(i + ".") for i in ids)


def load_known(path: Path = KNOWN) -> dict:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return {"known": data.get("known", []), "version": data.get("version", [])}


def align(ne: list[dict], en: list[dict], doc: str, known: dict | None = None) -> list[dict]:
    """Return one record per clause ID present in either language, in document order."""
    known = load_known() if known is None else known
    nm = {c["id"]: c for c in ne}
    em = {c["id"]: c for c in en}
    order = [c["id"] for c in ne]
    seen = set(order)
    prev = None
    for c in en:  # en-only ids go after their English predecessor
        if c["id"] not in seen:
            at = order.index(prev) + 1 if prev in seen else 0
            order.insert(at, c["id"])
            seen.add(c["id"])
        prev = c["id"]
    ratios = {}
    for i in order:
        if i in nm and i in em and nm[i]["text"] and em[i]["text"]:
            ratios[i] = len(em[i]["text"]) / len(nm[i]["text"])
    band = ratio_band(list(ratios.values()))
    kn = [k for k in known["known"] if k["doc"] == doc]
    kv = [k for k in known["version"] if k["doc"] == doc]
    out = []
    for i in order:
        n, e = nm.get(i), em.get(i)
        flags: set[str] = set()
        notes: list[str] = []
        if n and e:
            status = "paired"
            garbled = n["text_quality"] == "garbled"
            if numbers(n["text"], "ne", words=not garbled) != numbers(e["text"], "en", words=not garbled):
                flags.add("numbers-differ")
            if sorted(n["refs"]) != sorted(e["refs"]):
                flags.add("refs-differ")
            if band and i in ratios and not band[0] <= ratios[i] <= band[1]:
                flags.add("length-outlier")
            if n["version"]["as_of"] != e["version"]["as_of"] and any(covers(k["ids"], i) for k in kv):
                flags.add("version-differs")
        else:
            status = "ne-only" if n else "en-only"
        if n and n["text_quality"] == "garbled":
            flags.add("garbled-ne")
        for k in kn:
            if covers(k["ids"], i):
                flags.add("known-difference")
                notes.append(k["note"])
        for k in kv:
            if covers(k["ids"], i) and n and e and n["version"]["as_of"] != e["version"]["as_of"]:
                notes.append(k["note"])
        out.append({"id": i, "ne_seq": n["seq"] if n else None, "en_seq": e["seq"] if e else None,
                    "status": status, "flags": sorted(flags), "notes": sorted(set(notes))})
    return out


def is_pilot(doc: str, cid: str) -> bool:
    return doc in PILOT_DOCS or any(covers([p], cid) for p in PILOT_PREFIXES)


def write_jsonl(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in records) + "\n",
                    encoding="utf-8")


def review_queue(results: dict[str, list[dict]]) -> str:
    lines = ["# Translation review queue", "",
             "Generated by `python -m app.corpus.align`. Pilot provisions (Arts 57-60, 134, 136, Schedules 5-9 "
             "of the Constitution) and the Coordination Act. IDs and flags only; no clause text.", ""]
    rows = [(d, r) for d, recs in results.items() for r in recs if is_pilot(d, r["id"])]
    flagged = [(d, r) for d, r in rows if r["flags"]]
    unpaired = [(d, r) for d, r in rows if r["status"] != "paired" and not r["flags"]]
    lines.append(f"{len(flagged)} flagged clause IDs, {len(unpaired)} further unpaired IDs.")
    lines.append("")
    for fl in FLAGS:
        sel = [(d, r) for d, r in flagged if fl in r["flags"]]
        if not sel:
            continue
        lines.append(f"## {fl} ({len(sel)})")
        lines.append("")
        for d in results:
            ids = [r["id"] + ("" if r["status"] == "paired" else f" [{r['status']}]") for dd, r in sel if dd == d]
            if ids:
                lines += [f"{d}: " + ", ".join(ids), ""]
        if fl in ("known-difference", "version-differs"):
            notes = {}
            for d, r in sel:
                for n in r["notes"]:
                    notes.setdefault((d, n), []).append(r["id"])
            for (d, n), ids in sorted(notes.items()):
                lines.append(f"- {', '.join(ids)}: {n}")
            lines.append("")
    if unpaired:
        lines += [f"## unpaired without other flags ({len(unpaired)})", ""]
        for d in results:
            ids = [f"{r['id']} [{r['status']}]" for dd, r in unpaired if dd == d]
            if ids:
                lines += [f"{d}: " + ", ".join(ids), ""]
    return "\n".join(lines).rstrip() + "\n"


def summary(recs: list[dict]) -> str:
    st = Counter(r["status"] for r in recs)
    fl = Counter(f for r in recs for f in r["flags"])
    return f"{dict(sorted(st.items()))} flags {dict(sorted(fl.items()))}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", type=Path, default=common.CORPUS)
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args(argv)
    out = a.out or a.corpus / "align"
    known = load_known()
    results = {}
    for kind, doc in DOCS:
        d = a.corpus / kind / doc
        if not (d / "ne.jsonl").exists() or not (d / "en.jsonl").exists():
            print(f"skip {doc}: clause files missing (run the extractors first)")
            continue
        recs = align(common.read_clauses(d / "ne.jsonl"), common.read_clauses(d / "en.jsonl"), doc, known)
        ids = {r["id"] for r in recs}
        for k in known["known"] + known["version"]:
            if k["doc"] == doc:
                for i in k["ids"]:
                    if i not in ids:
                        print(f"warning: align_known.toml id {i} not in {doc}")
        results[doc] = recs
        write_jsonl(out / f"{doc}.jsonl", recs)
        print(f"{doc}: {len(recs)} records; {summary(recs)}")
    (out / "review-queue.md").write_text(review_queue(results), encoding="utf-8")
    print(f"wrote {out / 'review-queue.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
