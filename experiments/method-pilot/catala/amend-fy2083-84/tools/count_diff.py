"""Count the lines the amendment changed, code only (measurement, not law).

Runs `diff -u` between each frozen source and its amended copy (the F2 source
was renamed, so the pair is given explicitly) and classifies every added or
removed line by where it sits in its own file:
- Catala: inside a ```catala / ```catala-metadata block -> code (a line whose
  text starts with '#' -> code comment); outside -> quoted law, gloss or prose
  (not code);
- Python and TOML: every non-blank line is code; '#' lines and docstring lines
  are comments.
Blank lines are not counted. Usage: python3 tools/count_diff.py
"""
import json
import re
import subprocess
from pathlib import Path

AMEND = Path(__file__).resolve().parent.parent
FROZEN = AMEND.parent
PAIRS = [
    ("f2_income_tax_fy2082_83.catala_en", "f2_income_tax.catala_en"),
    ("clerk.toml", "clerk.toml"),
] + [(f"tools/{n}", f"tools/{n}") for n in (
    "catala_run.py", "f2_inputs.py", "run_f2_cases.py", "run_random.py",
    "check_properties.py", "count_lines.py", "formula_crosscheck.py")]
NEW = ["tools/count_diff.py"]


def regions(path):
    """For each 1-based line: 'code', 'comment', 'text' or 'blank'."""
    out = [None]
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    if path.suffix == ".catala_en":
        inc = False
        for l in lines:
            s = l.strip()
            if s.startswith("```"):
                inc = s.startswith("```catala")
                out.append("fence")
                continue
            if not s:
                out.append("blank")
            elif inc:
                out.append("comment" if s.startswith("#") else "code")
            else:
                out.append("text")
    else:
        indoc = False
        for l in lines:
            s = l.strip()
            if not s:
                out.append("blank")
                continue
            if path.suffix == ".py" and (s.startswith('"""') or indoc):
                q = s.count('"""')
                if s.startswith('"""'):
                    indoc = not (q >= 2) if not indoc else False
                elif q:
                    indoc = False
                out.append("comment")
                continue
            out.append("comment" if s.startswith("#") else "code")
    return out


def count(old, new):
    c = {"added": {}, "removed": {}}
    p = subprocess.run(["diff", "-u", str(old), str(new)], capture_output=True, text=True,
                       timeout=60)
    ro, rn = regions(old), regions(new)
    lo = ln = 0
    for l in p.stdout.splitlines():
        m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", l)
        if m:
            lo, ln = int(m.group(1)), int(m.group(2))
            continue
        if l.startswith("---") or l.startswith("+++"):
            continue
        if l.startswith("-"):
            k = ro[lo]
            c["removed"][k] = c["removed"].get(k, 0) + 1
            lo += 1
        elif l.startswith("+"):
            k = rn[ln]
            c["added"][k] = c["added"].get(k, 0) + 1
            ln += 1
        elif l.startswith(" "):
            lo += 1
            ln += 1
    return c


total = {"added": {}, "removed": {}}
files_changed = 0
report = {}
for o, n in PAIRS:
    c = count(FROZEN / o, AMEND / n)
    if c["added"] or c["removed"]:
        files_changed += 1
    report[f"{o} -> {n}"] = c
    for side in c:
        for k, v in c[side].items():
            total[side][k] = total[side].get(k, 0) + v
for n in NEW:
    r = regions(AMEND / n)
    c = {"added": {}, "removed": {}}
    for k in r[1:]:
        c["added"][k] = c["added"].get(k, 0) + 1
    report[f"(new) {n}"] = c
print(json.dumps({"per_file": report, "total_excluding_new_measurement_tool": total,
                  "files_changed": files_changed}, indent=1))
