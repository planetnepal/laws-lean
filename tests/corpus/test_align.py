"""app.corpus.align: unit tests on inline records, integration tests on the real clause files."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from app.corpus import align, common

FALLBACK_RAW = Path("/Users/lexlapax/projects/planetnepal/laws-lean/data/corpus/np/raw")


def rec(id, seq, text, lang, refs=(), quality="clean", as_of="a"):
    return {"id": id, "seq": seq, "text": text, "lang": lang, "refs": list(refs), "text_quality": quality,
            "version": {"as_of": as_of}}


NO_KNOWN = {"known": [], "version": []}


def test_numbers_nepali_digits_and_words():
    assert align.numbers("धारा ५७ को उपधारा (२) बमोजिम पन्ध्र दिन भित्र", "ne") == {"57": 1, "2": 1, "15": 1}
    assert align.numbers("कुल मतको पचास प्रतिशतभन्दा बढी", "ne") == {"50": 1, "percent": 1}
    assert align.numbers("१,००,००० रुपैयाँ र एक लाख", "ne") == {"100000": 1, "lakh": 1}
    assert align.numbers("छ महीनाभित्र", "ne") == {"6": 1}
    assert align.numbers("यो ऐन लागू हुन्छ र सम्पन्न भएको छ", "ne") == {}


def test_numbers_english_words():
    assert align.numbers("within fifteen days of Article 57", "en") == {"15": 1, "57": 1}
    assert align.numbers("thirty-five days and one hundred and sixty-five members", "en") == \
        {"35": 1, "100": 1, "65": 1}
    assert align.numbers("fifty percent, 5 per cent, 2 crore", "en") == {"50": 1, "5": 1, "percent": 2, "2": 1, "crore": 1}
    assert align.numbers("no one is eligible", "en") == {}


def test_numbers_match_across_languages():
    ne = align.numbers("पैंतीस दिन भित्र धारा ६३ बमोजिम", "ne")
    en = align.numbers("within thirty-five days under Article 63", "en")
    assert ne == en


def test_percentile_and_band():
    vals = list(range(1, 101))
    assert align.percentile(vals, 50) == pytest.approx(50.5)
    lo, hi = align.ratio_band([float(v) for v in vals])
    assert lo == pytest.approx(1.99) and hi == pytest.approx(99.01)
    assert align.ratio_band([1.0, 2.0]) is None


def test_status_and_flags():
    ne = [rec("s1", 1, "धारा ५ मा तीन जना", "ne"), rec("s2", 2, "केही", "ne", refs=["s1"]),
          rec("s3", 3, "छैन", "ne", quality="garbled")]
    en = [rec("s1", 1, "Article 5 and four persons", "en"), rec("s2", 2, "Some", "en"),
          rec("s2a", 3, "Extra", "en"), rec("s3", 4, "none", "en")]
    out = {r["id"]: r for r in align.align(ne, en, "d", NO_KNOWN)}
    assert [r for r in out] == ["s1", "s2", "s2a", "s3"]
    assert out["s1"]["status"] == "paired" and out["s1"]["flags"] == ["numbers-differ"]
    assert out["s2"]["flags"] == ["refs-differ"]
    assert out["s2a"]["status"] == "en-only" and out["s2a"]["ne_seq"] is None and out["s2a"]["en_seq"] == 3
    assert out["s3"]["flags"] == ["garbled-ne"]
    assert all("text" not in r for r in out.values())


def test_ne_only_status():
    out = align.align([rec("s1", 1, "क", "ne")], [], "d", NO_KNOWN)
    assert out[0]["status"] == "ne-only" and out[0]["en_seq"] is None


def test_length_outlier():
    ne = [rec(f"s{i}", i, "क" * 100, "ne") for i in range(1, 51)]
    en = [rec(f"s{i}", i, "a" * 100, "en") for i in range(1, 51)]
    en[9] = rec("s10", 10, "a" * 1000, "en")
    out = {r["id"]: r for r in align.align(ne, en, "d", NO_KNOWN)}
    assert out["s10"]["flags"] == ["length-outlier"]
    assert out["s11"]["flags"] == []


def test_known_and_version_flags():
    known = {"known": [{"doc": "d", "ids": ["s2"], "note": "n1"}],
             "version": [{"doc": "d", "ids": ["s3"], "note": "n2"}]}
    ne = [rec("s2", 1, "क", "ne", as_of="new"), rec("s2.a", 2, "क", "ne", as_of="new"),
          rec("s3", 3, "क", "ne", as_of="new"), rec("s4", 4, "क", "ne", as_of="new")]
    en = [rec("s2", 1, "a", "en", as_of="old"), rec("s2.a", 2, "a", "en", as_of="old"),
          rec("s3", 3, "a", "en", as_of="old"), rec("s4", 4, "a", "en", as_of="old")]
    out = {r["id"]: r for r in align.align(ne, en, "d", known)}
    assert out["s2"]["flags"] == ["known-difference"] and out["s2"]["notes"] == ["n1"]
    assert out["s2.a"]["flags"] == ["known-difference"]
    assert out["s3"]["flags"] == ["version-differs"] and out["s3"]["notes"] == ["n2"]
    assert out["s4"]["flags"] == []


def test_known_toml_parses():
    k = align.load_known()
    assert any("sch9.2" in x["ids"] for x in k["known"])
    assert all(x["note"] for x in k["known"] + k["version"])


# --- integration ----------------------------------------------------------------------------

def raw_dir():
    env = os.environ.get("LAWS_LEAN_RAW")
    if env and Path(env).is_dir():
        return Path(env)
    return FALLBACK_RAW if FALLBACK_RAW.is_dir() else None


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    raw = raw_dir()
    if raw is None:
        pytest.skip("raw corpus not available")
    root = Path(__file__).resolve().parents[2]
    for mod in ("constitution", "acts"):
        subprocess.run([sys.executable, "-m", f"app.corpus.{mod}", "--raw", str(raw)], cwd=root, check=True,
                       capture_output=True)
    outs = []
    for n in (1, 2):
        out = tmp_path_factory.mktemp(f"align{n}")
        subprocess.run([sys.executable, "-m", "app.corpus.align", "--out", str(out)], cwd=root, check=True,
                       capture_output=True)
        outs.append(out)
    return outs


def load(out, doc):
    return {r["id"]: r for r in common.read_clauses(out / f"{doc}.jsonl")}


def test_integration_flags(built):
    c = load(built[0], "constitution-of-nepal-2072")
    assert "known-difference" in c["sch9.2"]["flags"]
    assert c["art182.6.proviso1"]["status"] == "en-only"
    a = load(built[0], "federal-province-local-coordination-act-2077")
    assert "version-differs" in a["s28.3"]["flags"]
    assert "garbled-ne" in a["s28.3"]["flags"]


def test_integration_deterministic(built):
    for name in ("constitution-of-nepal-2072.jsonl", "federal-province-local-coordination-act-2077.jsonl",
                 "review-queue.md"):
        assert (built[0] / name).read_bytes() == (built[1] / name).read_bytes()
