"""Cross-check results/random.tsv against the closed formula in
interpretation.md (fy2082-83:formula). Plumbing, not law: an independent
second computation of the same reading, used only to catch glue errors.

Usage: python3 tools/formula_crosscheck.py
"""
from fractions import Fraction as F
from pathlib import Path

ARM = Path(__file__).resolve().parent.parent


def tax(y, couple, f, woman):
    E, B, C = (60_000_000, 80_000_000, 110_000_000) if couple else (50_000_000, 70_000_000, 100_000_000)
    D, G = 200_000_000, 500_000_000

    def cl(v, lo, hi):
        return max(0, min(v, hi) - lo) if v > lo else 0
    t = (f * F(1, 100) * min(y, E) + F(1, 10) * cl(y, E, B) + F(1, 5) * cl(y, B, C)
         + F(3, 10) * cl(y, C, D) + F(9, 25) * cl(y, D, G) + F(39, 100) * max(y - G, 0))
    return t * F(9, 10) if woman else t


bad = n = 0
for line in open(ARM / "results" / "random.tsv"):
    y, st, t = line.rstrip("\n").split("\t")
    y = int(y)
    couple = st.startswith("couple")
    if st == "couple-one-exempt":
        lo, hi = t[len("unsettled:"):].split("..")
        ok = F(lo) == tax(y, True, 0, False) and F(hi) == tax(y, True, 1, False)
    else:
        ok = F(t) == tax(y, couple, 0 if "exempt" in st else 1, st == "woman-remuneration")
    n += 1
    bad += not ok
print(f"rows {n}, differences {bad}")
