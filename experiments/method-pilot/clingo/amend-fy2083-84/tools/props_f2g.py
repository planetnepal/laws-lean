"""F2g: FY 2083/84 minus FY 2082/83 per status, every income up to (qmax+1) lakh, per reading.
Clingo derives the difference on every lakh edge and open block (enc/props_f2g.lp); this script only
merges the per-block signs into income ranges (exact fractions for a sign change inside a block)."""
import json, sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asp import ARM, run, readings_text, py
from run_f2 import status_facts
from props_f2 import STATUSES, st_name
from log import Log

K = 10 ** 7
SHOW = {"dat", "dopen", "f2g_premise", "f2g_pos", "f2g_cross", "f2g_tail_fail", "f2g_tail", "last_edge"}

def sign(x): return (x > 0) - (x < 0)
NAME = {1: "positive", 0: "zero", -1: "negative"}

def ranges(dat, dopen, qmax):
    """Segments of [0, (qmax+1)K] paisa with constant sign of the difference, merged."""
    segs = []  # (lo, lo_incl, hi, hi_incl, sign)
    def add(lo, li, hi, hi_, s):
        if segs and segs[-1][4] == s and (segs[-1][3] or li):
            segs[-1] = (segs[-1][0], segs[-1][1], hi, hi_, s)
        else:
            segs.append((lo, li, hi, hi_, s))
    for q in range(qmax + 2):
        y = q * K
        add(y, True, y, True, sign(dat[q]))
        if q > qmax: break
        lo, hi = dopen[q]
        if sign(lo) * sign(hi) < 0:  # d(R) = lo + (hi - lo) R / K crosses zero at R* = -lo K / (hi - lo)
            r = Fraction(-lo * K, hi - lo)
            add(y, False, y + r, False, sign(lo))
            add(y + r, True, y + r, True, 0)  # an income only if r is a whole paisa
            add(y + r, False, y + K, False, sign(hi))
        elif lo == 0 and hi == 0:
            add(y, False, y + K, False, 0)
        else:
            add(y, False, y + K, False, sign(lo) or sign(hi))
    out = []
    for lo, li, hi, hi_, s in segs:
        rs = lambda v: str(v / 100) if isinstance(v, Fraction) and v.denominator != 1 else f"{int(v) // 100}" + ("" if int(v) % 100 == 0 else f".{int(v) % 100:02d}")
        out.append(f"{'[' if li else '('}Rs {rs(Fraction(lo))}, Rs {rs(Fraction(hi))}{']' if hi_ else ')'} {NAME[s]}")
    return out

def check(readings, log, qmax=10000):
    res, tot = {}, {"atoms": 0, "ground_s": 0.0, "solve_s": 0.0, "max_atoms_one_grounding": 0}
    for status, sched, ex in STATUSES:
        n, o = st_name(status) + "_new", st_name(status) + "_old"
        facts = status_facts(n, status, sched, ex, "2083-84") + status_facts(o, status, sched, ex, "2082-83")
        facts.append(f"yoy({n}, {o}).")
        ms, st = run([ARM / "enc/f2.lp", ARM / "enc/props_f2g.lp"], readings_text(readings) + "\n".join(facts) + "\n",
                     shows=SHOW, args=[f"-c qmax={qmax}"], timeout=120)
        log(f"F2g readings={readings or 'default'} status={status} atoms={st['atoms']} ground={st['ground_s']}s solve={st['solve_s']}s")
        tot["atoms"] += st["atoms"]; tot["ground_s"] = round(tot["ground_s"] + st["ground_s"], 3)
        tot["solve_s"] = round(tot["solve_s"] + st["solve_s"], 3)
        tot["max_atoms_one_grounding"] = max(tot["max_atoms_one_grounding"], st["atoms"])
        A = {}
        for s in ms[0]:
            A.setdefault(s.name, []).append(tuple(py(a) for a in s.arguments))
        per = {}
        for x in sorted({a[1] for a in A.get("dat", [])}):
            dat = {a[2]: a[3] for a in A["dat"] if a[1] == x}
            dop = {a[2]: (a[3], a[4]) for a in A["dopen"] if a[1] == x}
            tail = [a for a in A.get("f2g_tail", []) if a[1] == x]
            per[x] = {"ranges": ranges(dat, dop, qmax),
                      "positive_points": len([a for a in A.get("f2g_pos", []) if a[1] == x]),
                      "sign_changes_inside_block": [list(a[2:]) for a in A.get("f2g_cross", []) if a[1] == x],
                      "tail_from_last_edge": {"diff_rs_at_edge": tail[0][2], "slope_rs_per_lakh": tail[0][3]} if tail else None,
                      "tail_fail": len([a for a in A.get("f2g_tail_fail", []) if a[1] == x]),
                      "worked_rs": {r: dat.get(r) for r in (0, 5, 7, 10, 20, 50, 60)}}
        res[status] = {"premise": bool(A.get("f2g_premise")), "last_edge": A.get("last_edge"), "variants": per}
    return res, tot

READINGS = [("adopted (first-band-scope=all-income)", {}),
            ("first-band-scope=employment-only", {"F2-first-band-scope": "employment-only"}),
            ("first-band-scope=literal-cliff", {"F2-first-band-scope": "literal-cliff"}),
            ("womens-rebate=exclude-1pct", {"F2-womens-rebate": "exclude-1pct"}),
            ("observation: FY 2082/83 surcharge=percentage-points", {"F2-surcharge": "percentage-points"}),
            ("observation: 1pct=only-within-band-a", {"F2-1pct": "only-within-band-a"})]

if __name__ == "__main__":
    log = Log("f2g")
    out = {}
    for name, rd in READINGS:
        r, st = check(rd, log)
        out[name] = {"readings": rd, "stats": st, "by_status": r}
        npos = sum(v["positive_points"] for s in r.values() for v in s["variants"].values())
        log(f"{name}: positive points/blocks={npos}, stats={st}")
    (ARM / "results" / "props_f2g.json").write_text(json.dumps(out, indent=1, default=str))
