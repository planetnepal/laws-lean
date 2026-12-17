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
    used: dict[str, list[str]] | None = None    # theorem -> the axioms it uses


def axioms(timeout: int = 900) -> AxiomReport:
    """`#print axioms` on every theorem listed in Axioms.lean."""
    p = lake("env", "lean", "Axioms.lean", timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"axiom check failed:\n{p.stdout[-4000:]}{p.stderr[-2000:]}")
    out = p.stdout
    bad, per = {}, {}
    for m in re.finditer(r"'([^']+)' depends on axioms: \[([^\]]*)\]", out):
        used = {a.strip() for a in m.group(2).split(",") if a.strip()}
        per[m.group(1)] = sorted(used)
        if used - ALLOWED_AXIOMS:
            bad[m.group(1)] = used - ALLOWED_AXIOMS
    for m in re.finditer(r"'([^']+)' does not depend on any axioms", out):
        per[m.group(1)] = []
    free = sum(1 for v in per.values() if not v)
    return AxiomReport(len(per), free, bad, "sorryAx" in out, per)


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


def kind(case: dict) -> str:
    """Which question a case asks, from its input fields (the signed case format)."""
    i = case["input"]
    for key, k in (("matter", "c-matters.jsonl"), ("function", "c-functions.jsonl"), ("enacted_by", "c-laws.jsonl"),
                   ("provision", "f1.jsonl"), ("schedule", "f2.jsonl")):
        if key in i:
            return k
    raise ValueError(f"{case.get('id')}: input names no matter, function, law, provision or schedule")


def case_line(file: str | None, case: dict, entry: dict) -> str:
    file = file if file in CASE_FILES[:5] else kind(case)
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
    def correct(self) -> bool | None:
        if "outcome" not in self.entry:
            return None          # a new case: nothing to compare with
        want, got = self.entry["outcome"], self.outcome
        if set(want) == {"unsettled"} == set(got) and isinstance(want["unsettled"], str):
            return True          # both say the text settles nothing; the explanation may differ
        return json.dumps(want, sort_keys=True) == json.dumps(got, sort_keys=True)


def load_cases(files: list[str] = CASE_FILES) -> list[tuple[str, dict]]:
    return [(f, json.loads(raw)) for f in files
            for raw in (CASES / f).read_text(encoding="utf-8").splitlines() if raw.strip()]


def answer(files: list[str] = CASE_FILES, timeout: int = 300, cases: list[tuple[str, dict]] | None = None) -> list[Answer]:
    """Run every expected entry of the given cases through the executable. A case without `expected`
    is answered under each of its `readings` (default: the adopted readings)."""
    rows = []
    for f, case in (load_cases(files) if cases is None else cases):
        entries = case.get("expected") or [{"readings": r} for r in case.get("readings", [{}])]
        rows += [(f, case, e) for e in entries]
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
    log(f"answered {len(answers)}; {sum(a.correct is True for a in answers)} correct, "
        f"{sum(a.correct is False for a in answers)} wrong")
    return answers


# --- links between `.rule` files and Lean, and the status of each theorem ---------------------------

RULES = ROOT / "data/rules/np"
STATUS_ORDER = ["dismissed", "llm-suggested", "draft", "formal"]   # weakest first
_DOC_DEF = re.compile(r"/--(?P<doc>(?:(?!-/).)*?)-/\s*(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable)\s+)*"
                      r"(?:def|abbrev|theorem)\s+(?P<name>[^\s:(]+)", re.S)


def theorems() -> list[str]:
    """The protocol properties: every theorem `Axioms.lean` checks."""
    return re.findall(r"^#print axioms (\S+)", (LEAN / "Axioms.lean").read_text(encoding="utf-8"), re.M)


def citations() -> dict[str, set[str]]:
    """Lean definition (full name) -> the `.rule` ids its doc comment cites after `rules:`."""
    out = {}
    for path in sorted((LEAN / "LawsLean").rglob("*.lean")):
        text = path.read_text(encoding="utf-8")
        ns = re.search(r"^namespace (\S+)", text, re.M)
        for m in _DOC_DEF.finditer(text):
            doc = m.group("doc")
            if "rules:" in doc:
                ids = set(doc.split("rules:", 1)[1].split())
                out[f"{ns.group(1)}.{m.group('name')}" if ns else m.group("name")] = ids
    return out


def rule_status(directory: Path = RULES) -> dict[str, str]:
    from app.rulespec.validate import has_errors, load_corpus
    files, issues = load_corpus(directory)
    if has_errors(issues):
        raise ValueError("invalid .rule files")
    return {f.header["id"]: f.header["status"] for f in files}


def dependencies(timeout: int = 900) -> dict[str, set[str]]:
    """Every LawsLean theorem and definition -> the LawsLean constants it rests on (Deps.lean)."""
    p = lake("env", "lean", "Deps.lean", timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"dependency walk failed:\n{p.stdout[-4000:]}{p.stderr[-2000:]}")
    out = {}
    for line in p.stdout.splitlines():
        kind, name, deps = (line.split("\t") + [""])[:3]
        out[name] = set(filter(None, deps.split(",")))
    return out


@dataclass
class LinkReport:
    unknown: dict[str, set[str]]      # Lean definition -> cited ids with no `.rule` file
    uncited: set[str]                 # formal rules no Lean definition cites
    status: dict[str, tuple[str, set[str]]]   # theorem -> (weakest status, rules it rests on)


def links(deps: dict[str, set[str]] | None = None) -> LinkReport:
    """The link check (design section 3, step 3) and status propagation: a theorem is `formal` only when
    every rule its definitions cite is `formal`; otherwise it carries the weakest status among them."""
    cites, statuses = citations(), rule_status()
    deps = dependencies() if deps is None else deps
    unknown = {d: ids - statuses.keys() for d, ids in cites.items() if ids - statuses.keys()}
    cited = set().union(*cites.values()) if cites else set()
    # Only the slices Lean encodes (lean_gen: C, F1, F2) must be cited; a signed rule in a slice with no
    # Lean encoding yet (e.g. constitution/art273-274) waits for one and is not a link failure.
    from app.rulesolve import lean_gen
    encoded = set().union(*(rule_status(d) for d in (lean_gen.RULES_C, lean_gen.RULES_F1, lean_gen.RULES_F2)))
    uncited = {r for r, s in statuses.items() if s == "formal" and r in encoded and r not in cited}
    status = {}
    for t in theorems():
        rests = set().union(*(cites.get(d, set()) for d in deps.get(t, set()) | {t}))
        weakest = min((statuses[r] for r in rests if r in statuses), key=STATUS_ORDER.index, default="formal")
        status[t] = (weakest, rests)
    return LinkReport(unknown, uncited, status)
