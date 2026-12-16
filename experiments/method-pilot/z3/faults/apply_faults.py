"""Phase 2: copy the frozen encoding to faults/<id>/src and re-encode the edited provision.

Each fault is a textual edit of the encoding at the clause the fault names (cases/faults.toml).
The unified diff of every edit is written to faults/<id>/edit.diff.
Usage: python -B faults/apply_faults.py
"""
from __future__ import annotations

import difflib
import shutil
from pathlib import Path

ARM = Path(__file__).resolve().parent.parent
SRC = ARM / "src"

EDITS = {
    # Schedule 5 item 22 (citizenship, passport, visa, immigration) moved into Schedule 6.
    "C-fault-1": [("c_model.py",
                   '        self.edits = edits or {}\n',
                   '        self.edits = edits or {"schedule_of": {"sch5.22": "sch6"}}  # FAULT: sch5.22 now in Schedule 6\n')],
    # Article 58 and Schedule 5 item 35 deleted.
    "C-fault-2": [("c_model.py",
                   'RESIDUAL_RULES = ["art58", "sch5.35"]   # C-residual = R1: one default stated twice\n',
                   'RESIDUAL_RULES = []   # FAULT: art58 and sch5.35 deleted\n'),
                  ("c_model.py",
                   '        self.edits = edits or {}\n',
                   '        self.edits = edits or {"delete_items": ["sch5.35"]}  # FAULT: sch5.35 deleted\n')],
    # Article 57(6) and 57(7) deleted.
    "C-fault-3": [("c_model.py",
                   'PRIORITY_RULES = [\n    ("art57.6", ["sch7", "sch9"], "federation", ["province", "local"]),\n'
                   '    ("art57.7", ["sch9"], "province", ["local"]),\n]\n',
                   'PRIORITY_RULES = []  # FAULT: art57.6 and art57.7 deleted\n')],
    # An overlaps edge between sch5.25 (measurement) and sch6.21 (management of trusts).
    "C-fault-4": [("c_model.py",
                   '        self.edits = edits or {}\n',
                   '        self.edits = edits or {"add_edges": [{"id": "fault4", "kind": "overlaps", "from": "sch5.25", '
                   '"to": "sch6.21"}]}  # FAULT: added ontology edge\n')],
    # s6(2): "fifteen percent to the local level" -> "sixteen percent".
    "F1-fault-1": [("f1_model.py",
                    '"local": F(3, 20)},\n             "holder": "federation", "clause": "s6.2"},',
                    '"local": F(4, 25)},  # FAULT: sixteen percent\n             "holder": "federation", "clause": "s6.2"},')],
    # Section 6A deleted.
    "F1-fault-2": [("f1_model.py",
                    '    "s6a.2": {"shares": {"province": F(3, 5), "local": F(2, 5)}, "holder": "province",\n'
                    '              "clause": "s6a.2"},\n',
                    '    # FAULT: section 6A deleted\n')],
    # Rounding convention: round every share down, leftover paisa to nobody (replaces the test
    # conventions of the reference interpretation; the Act's admissible class D is untouched).
    "F1-fault-3": [("f1_model.py",
                    '    names = list(shares)\n',
                    '    if rounding in ("largest-remainder", "holder-keeps"):\n'
                    '        rounding = "drop-remainder"  # FAULT: every share rounded down, leftover to nobody\n'
                    '    names = list(shares)\n')],
    # sch1.1.1.a: "up to five lakh rupees" -> "up to fifty lakh rupees".
    "F2-fault-1": [("f2_model.py",
                    '"a_hi": 50_000_000,     # sch1.1.1.a',
                    '"a_hi": 500_000_000,    # FAULT: fifty lakh. sch1.1.1.a')],
    # sch1.1.1.b: "ten percent" -> "one percent".
    "F2-fault-2": [("f2_model.py",
                    '"rate_b": F(1, 10),     # sch1.1.1.b  ten percent',
                    '"rate_b": F(1, 100),    # FAULT: one percent. sch1.1.1.b')],
    # sch1.1.1.c: "Rs 25,000 on the first seven lakh" -> "Rs 35,000".
    "F2-fault-3": [("f2_model.py",
                    '"fixed_c": 2_500_000,   # sch1.1.1.c',
                    '"fixed_c": 3_500_000,   # FAULT: Rs 35,000. sch1.1.1.c')],
    # sch1.1.1.a.proviso1 deleted: exempt individuals also pay the 1%.
    "F2-fault-4": [("f2_model.py",
                    '    prov = f"{c}.a.proviso1"\n',
                    '    prov = f"{c}.a.proviso1"\n'
                    '    if c == f"{FY}:sch1.1.1":\n'
                    '        exempt_kind = "none"  # FAULT: the individual proviso is deleted\n')],
}


def main():
    for fid, edits in EDITS.items():
        dst = ARM / "faults" / fid
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(SRC, dst / "src", ignore=shutil.ignore_patterns("__pycache__"))
        diffs = []
        for fname, old, new in edits:
            p = dst / "src" / fname
            before = p.read_text(encoding="utf-8")
            assert before.count(old) == 1, (fid, fname, before.count(old))
            after = before.replace(old, new)
            p.write_text(after, encoding="utf-8")
            diffs += difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                          f"src/{fname}", f"faults/{fid}/src/{fname}")
        (dst / "edit.diff").write_text("".join(diffs), encoding="utf-8")
        print(fid, "applied", len(edits), "edit(s)")


if __name__ == "__main__":
    main()
