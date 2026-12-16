"""Count lines in the literate Catala files: quoted law, gloss, other prose,
code and code comments. Usage: python3 tools/count_lines.py [files...]"""
import re
import sys
from pathlib import Path

ARM = Path(__file__).resolve().parent.parent
DEV = re.compile(r"[ऀ-ॿ]")


def count(path):
    c = {"quoted_law": 0, "gloss": 0, "prose": 0, "code": 0, "code_comment": 0, "blank": 0}
    in_code = False
    in_gloss = False
    for line in open(path, encoding="utf-8"):
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code if s == "```" or s.startswith("```catala") else in_code
            c["code" if in_code or s == "```" else "prose"] += 0
            continue
        if not s:
            c["blank"] += 1
            in_gloss = False
            continue
        if in_code:
            c["code_comment" if s.startswith("#") else "code"] += 1
        elif s.startswith("*Gloss"):
            c["gloss"] += 1
            in_gloss = True
        elif in_gloss:
            c["gloss"] += 1
        elif DEV.search(s) and (s.startswith(("**s", "**fy")) or s.startswith("| sch4") or c.get("_law")):
            c["quoted_law"] += 1
            c["_law"] = True
            continue
        else:
            c["prose"] += 1
        c["_law"] = False
    c.pop("_law", None)
    return c


files = sys.argv[1:] or sorted(str(p) for p in ARM.glob("*.catala_en"))
tot = {}
for f in files:
    c = count(f)
    print(Path(f).name, c)
    for k, v in c.items():
        tot[k] = tot.get(k, 0) + v
print("total", tot)
