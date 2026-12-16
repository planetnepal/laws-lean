"""Record attempt 1 for F2: plain integers. (a) wrong answers from 32-bit wrap; (b) grounding growth
when the property ranges over every paisa of income."""
import sys, time
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from asp import ARM, run, py
from log import Log
log = Log("f2-naive")
enc = [ARM / "attempts/f2_naive.lp"]
# (a) case incomes
for y in [100000000, 200000000, 500000000, 500000001, 100000000000]:
    if y >= 2**31:
        log(f"income {y}: cannot even be written as a clingo integer (> 2^31-1); it would wrap to {((y + 2**31) % 2**32) - 2**31}")
        continue
    ms, st = run(enc, f"inc({y}).", shows={"tax100"})
    t = [py(a) for s in ms[0] for a in s.arguments][1]
    true = None
    log(f"income {y}: clingo tax*100 = {t} -> tax {Fraction(t,100)} paisa; atoms={st['atoms']}")
# (b) grounding over every paisa from 0 to N
for n in [10**4, 10**5, 10**6]:
    t0 = time.time()
    ms, st = run(enc, f"inc(0..{n}).", shows={"f2c_fail"})
    log(f"domain 0..{n}: atoms={st['atoms']} ground={st['ground_s']}s solve={st['solve_s']}s")
log("DONE")
