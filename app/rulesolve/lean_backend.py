"""The Lean 4 backend: build the Lake project, check its axioms, and answer cases.

Design: docs/decisions/2026-12-16-lean-backend-design.md. The Lean project is in `lean/`; it is the
method pilot's Lean arm, moved here. The compiled `lawslean` executable reads one tab-separated case
line per input line and writes `id<TAB>readings<TAB>outcome-json<TAB>note`.
"""

from dataclasses import dataclass
import datetime as dt
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
LEAN = Path(__file__).resolve().parent / "lean"
EXE = LEAN / ".lake/build/bin/lawslean"
CASES = ROOT / "experiments/method-pilot/cases"
CASE_FILES = ["c-matters.jsonl", "c-functions.jsonl", "c-laws.jsonl", "f1.jsonl",
              "f2.fy2082-83.jsonl", "f2.fy2083-84.jsonl"]
ALLOWED_AXIOMS = {"propext", "Quot.sound", "Classical.choice"}


def log(msg: str) -> None:
    print(f"{dt.datetime.now(dt.UTC):%FT%TZ} lean: {msg}", file=sys.stderr, flush=True)


def lake(*args: str, timeout: int) -> subprocess.CompletedProcess:
    """Run lake through a login shell, so that elan's PATH is set as on the work machines."""
    cmd = "lake " + " ".join(args)
    log(f"{cmd} start")
    p = subprocess.run(["zsh", "-lc", cmd], cwd=LEAN, capture_output=True, text=True, timeout=timeout)
    log(f"{cmd} end rc={p.returncode}")
    return p


def build(timeout: int = 1800) -> None:
    """Build the library (every theorem) and the executable."""
    for target in ("LawsLean", "lawslean"):
        p = lake("build", target, timeout=timeout)
        if p.returncode:
            raise RuntimeError(f"lake build {target} failed:\n{p.stdout[-4000:]}{p.stderr[-2000:]}")


@dataclass
class AxiomReport:
    theorems: int
    axiom_free: int
    disallowed: dict[str, set[str]]
    sorry: bool


def axioms(timeout: int = 900) -> AxiomReport:
    """`#print axioms` on every theorem listed in Axioms.lean."""
    p = lake("env", "lean", "Axioms.lean", timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"axiom check failed:\n{p.stdout[-4000:]}{p.stderr[-2000:]}")
    out = p.stdout
    bad, n, free = {}, 0, 0
    for m in re.finditer(r"'([^']+)' depends on axioms: \[([^\]]*)\]", out):
        n += 1
        used = {a.strip() for a in m.group(2).split(",") if a.strip()}
        if used - ALLOWED_AXIOMS:
            bad[m.group(1)] = used - ALLOWED_AXIOMS
    free = len(re.findall(r"does not depend on any axioms", out))
    return AxiomReport(n + free, free, bad, "sorryAx" in out)


def _readings(r: dict) -> str:
    return ";".join(f"{k}={v}" for k, v in r.items()) or "-"


def _other_law(text: str) -> str:
    """The C-law cases describe the other law in prose; reduce it to level|items|conflicts."""
    t = text.lower()
    if t.startswith("none") or t.startswith("no delegating law, and no conflicting"):
        return "none"
    level = "federation" if t.startswith("a federal") else "province" if t.startswith("a provincial") else None
    if level is None:
        return "none"
    m = re.search(r"under (sch\d+\.\d+)", t)
    return f"{level}|{m.group(1) if m else '-'}|{'0' if 'does not conflict' in t else '1'}"


def case_line(file: str, case: dict, entry: dict) -> str:
    i, rs = case["input"], _readings(entry["readings"])
    if file == "c-matters.jsonl":
        f = ["CM", case["id"], rs, i["matter"], i["level"]]
    elif file == "c-functions.jsonl":
        f = ["CF", case["id"], rs, i["function"]]
    elif file == "c-laws.jsonl":
        f = ["CL", case["id"], rs, i["enacted_by"], ",".join(i["matters"]) or "-",
             "1" if "LGOA" in i["law"] else "0", _other_law(i["other_law"])]
    elif file == "f1.jsonl":
        ps = ",".join(f"{k}:{v}" for k, v in i.get("affected_provinces", {}).items()) or "-"
        ls = ",".join(f"{k}:{v}" for k, v in i.get("affected_locals", {}).items()) or "-"
        f = ["F1", case["id"], rs, i["provision"], str(i["pool"]), ps, ls,
             str(i["dcc_weight"]) if "dcc_weight" in i else "-", i.get("collected_by", "-")]
    else:
        f = ["F2", case["id"], rs, i["schedule"], str(i["taxable_income"]), str(i["employment_income"]),
             str(i["other_income"]), i["first_band_exempt"], "1" if i["womens_rebate"] else "0",
             case.get("fiscal_year", "2082-83")]
    return "\t".join(f)


@dataclass
class Answer:
    file: str
    case: dict
    entry: dict
    outcome: dict
    note: str

    @property
    def correct(self) -> bool:
        want, got = self.entry["outcome"], self.outcome
        if set(want) == {"unsettled"} == set(got) and isinstance(want["unsettled"], str):
            return True          # both say the text settles nothing; the explanation may differ
        return json.dumps(want, sort_keys=True) == json.dumps(got, sort_keys=True)


def answer(files: list[str] = CASE_FILES, timeout: int = 300) -> list[Answer]:
    """Run every expected entry of the given case files through the executable."""
    rows = []
    for f in files:
        for raw in (CASES / f).read_text(encoding="utf-8").splitlines():
            case = json.loads(raw)
            rows += [(f, case, e) for e in case["expected"]]
    lines = "\n".join(case_line(*r) for r in rows) + "\n"
    log(f"answering {len(rows)} entries")
    p = subprocess.run([str(EXE)], input=lines, capture_output=True, text=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"lawslean failed: {p.stderr[-2000:]}")
    outs = p.stdout.rstrip("\n").split("\n")
    if len(outs) != len(rows):
        raise RuntimeError(f"lawslean answered {len(outs)} of {len(rows)} entries")
    answers = []
    for (f, case, e), o in zip(rows, outs):
        oid, _, oj, note = (o.split("\t") + [""])[:4]
        if oid != case["id"]:
            raise RuntimeError(f"answer for {oid} where {case['id']} was asked")
        answers.append(Answer(f, case, e, json.loads(oj), note))
    log(f"answered {len(answers)}; {sum(a.correct for a in answers)} correct")
    return answers
