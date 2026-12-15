"""Machine repair of garbled Nepali text from Law Commission PDFs.

The Law Commission PDFs use a legacy Devanagari font whose glyph-to-Unicode map is broken
(see data/versions/fetch-reports/). Digits and structure survive; letters do not. This module
recovers a *readable* reading of such text. It never replaces the extracted text: callers store
the result in `Clause.text_normalised` and keep `text` byte-identical (FORMAT.md).

How the damage works (learned by aligning the Law Commission Constitution PDF text with the clean
MoLJPA DOCX text of the same Constitution, see `learn_stats` and tests/corpus/test_repair.py):

  * The glyph for the vowel sign ि is drawn BEFORE its consonant and comes out of the PDF as an
    ordinary consonant letter (म, ज, न, र, ध, ल, द, ग, व ...) ahead of the consonant it belongs to
    (मनयम = नियम).
  * The codepoint ि itself stands for the consonants त, व and ह (िथा = तथा, िा = वा, िुने = हुने)
    or, after some consonants, for a genuine ि (विषय).
  * The reph (र् written above the syllable) is a व glyph after the syllable (कायव = कार्य).
  * ष appears as the sequence र् (विर्य = विषय); the halant of a conjunct often comes out as a
    zero-width joiner or is lost (प्र‍ न = प्रश्न).

These facts form the ordered CHANNEL table below: every raw character may be read in several
ways, each with a cost. Which reading is right depends on the neighbouring letters, so the readings
are ranked by a character n-gram model and a word list trained on the clean Constitution text
(`Model`). The ambiguity cannot be removed by fixed rewrites alone (त/व/ह all look like ि).

Without a local clean Constitution the model is empty and only the channel costs decide, which is
much less accurate. Repair is a heuristic: output is for reading and search, not for citation.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

RULES_VERSION = "1"
NORMALISED_BY = f"app.corpus.repair@{RULES_VERSION}"

CONS = "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह"
PUNCT_LEAD = "(“\"'‘[{"
PUNCT_TRAIL = ")”\"'’]}.,;:।ः–-?!"
DEV_RE = re.compile(r"[\u0900-\u0963]")

# --------------------------------------------------------------------------- pre-pass (text level)
# Ordered whole-text rewrites applied before the word decoder.
PRE_RULES: list[tuple[str, re.Pattern, str, str]] = [
    ("pua", re.compile("[-]"), "",
     "private-use glyphs are list-bullet artefacts, never text"),
    ("rev-bracket", re.compile(r"(?<!\S)\)([^()\s]{1,5})\((?!\S)"), r"(\1)",
     "bidi-mirrored list marker ')२(' is '(२)'"),
    ("gap-after-halant", re.compile("([्‍])\\s+(?=[ऀ-ॿ])"), r"\1",
     "a halant or joiner never ends a word: 'प्राप् ि' is one word, 'स‍ चालन' too"),
    ("double-aa", re.compile("ाा+"), "ा",
     "some PDFs double the vowel sign ा (पााँच = पाँच, बााँडफााँट = बाँडफाँट)"),
    ("space", re.compile(r"[ \t\r\n ]+"), " ",
     "collapse whitespace"),
    ("gap-after-sign", re.compile("([क-ह][ृू]) (?=[क-ह])"), r"\1",
     "a space after कृ / कू inside a word (अनुकू ल = अनुकूल, कृ मिक = कृतिक)"),
]

# --------------------------------------------------------------------------- channel table
# (name, raw regex at the position, emit, cost, comment). Cost is in nats, lower is likelier; the
# identity reading of a character costs 0 unless a row with emit == the character says otherwise.
# Special emits: "<I>" the char is the ि-glyph: output nothing now, add ि after the next consonant
# cluster; "<R>" the char is a reph glyph: insert र् before the last output consonant cluster.
GLYPH_I_COST = {c: 2.6 for c in "मजनरधलदगव"}
GLYPH_I_COST.update({c: 3.4 for c in "भसकपखयशचछडघथबतफ"})
CHANNEL: list[tuple[str, str, str, float, str]] = [
    ("i-as-i", "ि", "ि", 1.3, "a real ि sign (common after व, म, न, ध, च)"),
    ("i-as-ta", "ि", "त", 1.5, "the codepoint ि stands for त (िथा = तथा)"),
    ("i-as-va", "ि", "व", 1.5, "... for व (िा = वा, सेिा = सेवा)"),
    ("i-as-ha", "ि", "ह", 1.7, "... for ह (िुनेछ = हुनेछ)"),
    ("i-as-ra", "ि", "र", 3.7, "... rarely for र"),
    ("i-as-halant", "ि", "्", 3.8, "... rarely for the halant of a conjunct"),
    ("i-as-rva", "ि", "र्व", 3.0, "... for र्व (सिोच्च = सर्वोच्च)"),
    ("i-as-jha", "ि", "झ", 3.0, "... for झ (सुिाि = सुझाव, सम्िनु = सम्झनु)"),
    ("i-as-shta", "ि", "ष्ट", 2.8, "... for the conjunct ष्ट (स्पिीकरण = स्पष्टीकरण)"),
    ("va-as-ha", "व", "ह", 2.8, "व stands for ह after a ि-glyph (मविला = महिला, पविचान = पहिचान)"),
    ("double-halant", "््", "्थ्", 0.8, "a doubled halant hides थ् (स्िास््य = स्वास्थ्य)"),
    ("r-halant-as-i", f"र्(?=[{CONS}])", "<I>", 1.4,
     "in the LGOA/Coordination Act PDFs the ि sign is drawn as र् before its consonant (गाउँपार्लका = गाउँपालिका)"),
    ("i-as-reph", "ि", "<R>", 2.2, "... and there the reph is drawn as ि after the syllable (कायिमा = कार्यमा)"),
    ("sha-as-kta", "श", "क्त", 3.2, "in the Income Tax PDFs श stands for क्त (व्यशिको = व्यक्तिको)"),
    ("kha-as-kta", "ख", "क्त", 3.2, "... and so does ख (व्यखि = व्यक्ति)"),
    ("reph", "व", "<R>", 2.0, "a व after a syllable is its reph (कायव = कार्य, गनव = गर्न)"),
    ("ra-halant-sa", "र्", "ष", 0.4, "ष is rendered as र् (भार्ा = भाषा)"),
    ("ja-joiner-sha", "ज(?=‍)", "श", 0.4, "श् + joiner shows as ज + joiner (सुमनज‍चि = सुनिश्चित)"),
    ("joiner-halant", "‍", "्", 0.2, "the zero-width joiner stands for the halant"),
    ("aa-as-halant", "ा", "्", 3.6, "ा sometimes stands for the halant"),
    ("cons-as-halant", f"[{CONS}](?=[{CONS}])", "्", 4.2, "a consonant sometimes stands for a halant"),
    ("ma-as-ta", "म", "त", 3.0, "म stands for त next to a ि-glyph"),
    ("ja-as-jha", "ज", "झ", 3.4, "ज stands for झ (बाजिएको = बाझिएको)"),
    ("ja-as-kha", "ज", "ख", 3.4, "ज stands for ख (लेजखएको = लेखिएको)"),
    ("joiner-sha", "\u200d", "श्", 0.9, "the joiner stands for श् (प्र‍ न = प्रश्न, आि‍यक = आवश्यक)"),
    ("joiner-nya", "\u200d", "ञ्", 1.4, "... or for ञ् (स‍ चालन = सञ्चालन)"),
    ("lost-reph", f"(?<=.)[{CONS}]", "र्\\g<0>", 3.6, "a reph is often lost altogether (गने = गर्ने, पने = पर्ने, अको = अर्को)"),
    ("ssht-from-i", "(?<=रा)ि", "ष्ट्र", 1.8, "the conjunct ष्ट्र collapses into one glyph (रािपमि = राष्ट्रपति)"),
    ("ssht-from-va", "(?<=रा)व", "ष्ट्र", 1.8, "... which may also read as व (राविय = राष्ट्रिय)"),
    ("ssht-from-ra", "(?<=रा)र", "ष्ट्र", 2.4, "... or as र (रारपति = राष्ट्रपति)"),
]
for _c, _w in GLYPH_I_COST.items():
    CHANNEL.append((f"glyph-i-{_c}", f"{_c}(?=[{CONS}])", "<I>", _w,
                    f"{_c} is the ि sign drawn before its consonant (मनयम = नियम, ददन = दिन)"))
COMPILED = [(n, re.compile(p), e, c, why) for n, p, e, c, why in CHANNEL]
IDENT_COST = {(p, e): c for _, p, e, c, _ in CHANNEL if p == e}


# --------------------------------------------------------------------------- edit distance
def edit_distance(a: str, b: str, band: int | None = None) -> int:
    """Levenshtein distance; `band` limits |i-j| for speed (distance is exact when <= band)."""
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    n, m = len(a), len(b)
    band = max(band or n, n - m)
    prev = list(range(m + 1))
    for i in range(1, n + 1):
        cur = [i] + [0] * m
        lo, hi = max(1, i - band), min(m, i + band)
        if lo > 1:
            cur[lo - 1] = 10 ** 9
        for j in range(lo, hi + 1):
            cur[j] = min(prev[j - 1] + (a[i - 1] != b[j - 1]), prev[j] + 1, cur[j - 1] + 1)
        if hi < m:
            cur[hi + 1:] = [10 ** 9] * (m - hi)
        prev = cur
    return prev[m]


# --------------------------------------------------------------------------- language model
class Model:
    """Character n-gram model (Witten-Bell back-off) and word list of clean Nepali text."""

    ORDER = 5

    def __init__(self, texts: list[str], lex_min: int = 1):
        self.counts: list[dict[str, Counter]] = [defaultdict(Counter) for _ in range(self.ORDER)]
        words: Counter = Counter()
        for t in texts:
            for w in t.split():
                core = w.strip(PUNCT_LEAD + PUNCT_TRAIL)
                if not core:
                    continue
                words[core] += 1
                s = "^" + core + "$"
                for i in range(1, len(s)):
                    for k in range(self.ORDER):
                        if i - k < 0:
                            break
                        self.counts[k][s[i - k:i]][s[i]] += 1
        self.words = {w for w, n in words.items() if n >= lex_min}
        self.vocab = len({c for ctr in self.counts[0].values() for c in ctr}) + 1
        self._tot = [{h: sum(c.values()) for h, c in lvl.items()} for lvl in self.counts]
        self._types = [{h: len(c) for h, c in lvl.items()} for lvl in self.counts]
        self.memo: dict[str, str] = {}
        self.empty = not words
        self.prob = lru_cache(maxsize=1 << 20)(self._prob)

    def _prob(self, hist: str, ch: str) -> float:
        hist = hist[-(self.ORDER - 1):]
        p = 1.0 / self.vocab
        for k in range(0, min(len(hist), self.ORDER - 1) + 1):
            h = hist[len(hist) - k:] if k else ""
            lvl = self.counts[k]
            if h not in lvl:
                break
            tot, typ = self._tot[k][h], self._types[k][h]
            p = (lvl[h][ch] + typ * p) / (tot + typ)
        return p

    def logp(self, word: str, final: bool = True) -> float:
        s = "^" + word + ("$" if final else "")
        return sum(math.log(self.prob(s[max(0, i - self.ORDER + 1):i], s[i])) for i in range(1, len(s)))


# --------------------------------------------------------------------------- decoder
def _expand(raw: str, i: int, out: str, pend: bool, cstart: int):
    """Yield (consumed, out, pending, cluster_start, cost) for each reading of raw[i:]."""
    readings = []
    ident = False
    for _, rx, emit, c, _ in COMPILED:
        m = rx.match(raw, i)
        if m:
            emit = m.expand(emit)
            readings.append((len(m.group(0)), emit, c))
            ident = ident or emit == m.group(0)
    if not ident:
        readings.append((1, raw[i], 0.0))
    for used, emit, c in readings:
        o, p, cs = out, pend, cstart
        if emit == "<I>":
            if p:
                continue
            p = True
        elif emit == "<R>":
            if cs < 0:
                continue
            o = o[:cs] + "र्" + o[cs:]
            cs += 2
        else:
            for e in emit:
                if e in CONS:
                    if not o or o[-1] not in ("्", "\u200d"):
                        cs = len(o)
                    o += e
                    nxt = raw[i + used] if i + used < len(raw) else ""
                    if p and nxt not in ("्", "\u200d"):
                        o += "ि"
                        p = False
                else:
                    o += e
        yield used, o, p, cs, c


def _score(out: str, cost: float, model: Model | None, lm_weight: float, final: bool = True) -> float:
    if model is None or model.empty:
        return cost
    return cost - lm_weight * model.logp(out, final)


def decode_word(raw: str, model: Model | None, lm_weight: float = 0.4, lex_bonus: float = 4.0,
                beam: int = 40) -> str:
    """Best clean reading of one garbled word (no surrounding punctuation)."""
    n = len(raw)
    layers: list[dict[tuple, float]] = [dict() for _ in range(n + 1)]
    layers[0][("", False, -1)] = 0.0
    for i in range(n):
        layer = layers[i]
        if len(layer) > beam:
            top = sorted(layer.items(), key=lambda kv: _score(kv[0][0], kv[1], model, lm_weight, False))[:beam]
            layer = dict(top)
        for (out, pend, cs), cost in layer.items():
            for used, o, p, c2, c in _expand(raw, i, out, pend, cs):
                key = (o, p, c2)
                tgt = layers[i + used]
                if key not in tgt or tgt[key] > cost + c:
                    tgt[key] = cost + c
    best, best_sc = raw, 1e18
    for (out, pend, _), cost in layers[n].items():
        if pend or not out:
            continue
        sc = _score(out, cost, model, lm_weight)
        if model is not None and not model.empty and out in model.words:
            sc -= lex_bonus
        if sc < best_sc:
            best, best_sc = out, sc
    return best


def repair_word(token: str, model: Model | None, **kw) -> str:
    core = token.strip(PUNCT_LEAD + PUNCT_TRAIL)
    if not core or not DEV_RE.search(core):
        return token
    lead = token[: token.index(core)]
    trail = token[len(lead) + len(core):]
    if model is not None and core in model.memo:
        fixed = model.memo[core]
    else:
        fixed = decode_word(core, model, **kw)
        if model is not None:
            model.memo[core] = fixed
    return lead + fixed + trail


def repair(text: str, model: Model | None = None, **kw) -> str:
    """Return the machine-repaired reading of garbled text (see module docstring)."""
    if model is None:
        model = default_model()
    for _, rx, rep, _ in PRE_RULES:
        text = rx.sub(rep, text)
    toks = text.strip().split(" ")
    out: list[str] = []
    i = 0
    while i < len(toks):
        w = repair_word(toks[i], model, **kw)
        if (i + 1 < len(toks) and model is not None and not model.empty
                and all(DEV_RE.search(t.strip(PUNCT_LEAD + PUNCT_TRAIL)) for t in toks[i:i + 2])):
            known = lambda t: t.strip(PUNCT_LEAD + PUNCT_TRAIL) in model.words
            w2 = repair_word(toks[i + 1], model, **kw)
            if not (known(w) and known(w2)):
                # a stray space inside a word (मार्फ ि = मार्फत): join when the whole is a known word
                joined = repair_word(toks[i] + toks[i + 1], model, **kw)
                if known(joined):
                    out.append(joined)
                    i += 2
                    continue
        out.append(w)
        i += 1
    return " ".join(out)


_DEFAULT: Model | None = None


def default_model() -> Model:
    """Model built from the local clean Constitution (empty when it has not been extracted)."""
    global _DEFAULT
    if _DEFAULT is None:
        from .common import CORPUS
        path = CORPUS / "constitution/constitution-of-nepal-2072/ne.jsonl"
        texts: list[str] = []
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                d = json.loads(line)
                texts += [d.get("heading") or "", d.get("text") or ""]
        _DEFAULT = Model(texts)
    return _DEFAULT


def normalise_clauses(clauses: list) -> None:
    """Fill `text_normalised` / `normalised_by` on every garbled clause (in place). `text` is untouched."""
    model = default_model()
    tag = NORMALISED_BY + ("-rules-only" if model.empty else "")
    for c in clauses:
        if c.text_quality == "garbled":
            c.text_normalised = repair(c.text, model)
            c.normalised_by = tag
