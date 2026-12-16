"""Glue: run clingo (Python API, clingo 5.8.3) on files plus extra text; return atoms and stats.

Every call has a wall-clock limit (clingo's own interrupt via solve handle + a grounding watchdog
is not available in-process, so grounding time is measured and reported)."""
import re, time
from pathlib import Path
import clingo

ARM = Path(__file__).resolve().parents[1]
PKT = ARM.parents[1] / "arms" / "packet"
PKT2 = ARM.parents[1] / "arms" / "packet-fy2083-84"

def rname(x):
    """Packet dispute/alternative name -> clingo constant."""
    return re.sub(r"[^a-z0-9]+", "_", x.lower()).strip("_")

def readings_text(overrides=None, base=ARM / "enc" / "readings_default.lp"):
    """Default readings with the given {dispute: alternative} replaced."""
    lines = base.read_text().splitlines()
    ov = {rname(k): rname(v) for k, v in (overrides or {}).items()}
    out = []
    for ln in lines:
        m = re.match(r"reading\((\w+),\s*(\w+)\)\.", ln)
        if m and m.group(1) in ov:
            ln = f"reading({m.group(1)}, {ov.pop(m.group(1))})."
        out.append(ln)
    for k, v in ov.items():
        out.append(f"reading({k}, {v}).")
    return "\n".join(out) + "\n"

def run(files, extra="", shows=None, models=1, args=(), timeout=300):
    """Ground and solve. Returns (list_of_models(each a list of symbols), stats dict)."""
    ctl = clingo.Control(["--warn=none", f"--models={models}", *args])
    for f in files:
        ctl.load(str(f))
    if extra:
        ctl.add("base", [], extra)
    t0 = time.time()
    ctl.ground([("base", [])])
    t1 = time.time()
    out = []
    with ctl.solve(yield_=True, async_=True) as h:
        while True:
            h.resume()
            if not h.wait(timeout):
                h.cancel(); raise TimeoutError("solve timeout")
            m = h.model()
            if m is None:
                break
            syms = m.symbols(atoms=True)
            if shows:
                syms = [s for s in syms if s.name in shows]
            out.append(syms)
    t2 = time.time()
    st = ctl.statistics
    stats = {"atoms": int(st["problem"]["lp"]["atoms"]),
             "rules": int(st["problem"]["lp"]["rules"]),
             "ground_s": round(t1 - t0, 3), "solve_s": round(t2 - t1, 3)}
    return out, stats

def py(sym):
    if sym.type == clingo.SymbolType.Number: return sym.number
    if sym.type == clingo.SymbolType.String: return sym.string
    if sym.type == clingo.SymbolType.Function and not sym.arguments: return sym.name
    return str(sym)
