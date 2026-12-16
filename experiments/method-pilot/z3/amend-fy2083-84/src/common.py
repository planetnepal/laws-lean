"""Shared helpers for the Z3 arm: paths, readings, rational formatting, tracked solvers.

Every rule of the encoding is added with `TrackedSolver.rule(clause_id, formula)`, which uses
assert_and_track-style tracking literals, so an unsat core names clause IDs.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import time
from fractions import Fraction
from pathlib import Path

import z3

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent                      # the arm folder (or a fault copy of it)
PACKET = Path(os.environ.get(
    "LAWS_LEAN_PACKET",
    "<repo>/experiments/method-pilot/arms/packet"))
PACKET_AMEND = Path(os.environ.get(
    "LAWS_LEAN_PACKET_AMEND",
    "<repo>/experiments/method-pilot/arms/packet-fy2083-84"))
RESULTS = ROOT / "results"
WITNESSES = ROOT / "witnesses"
RUNS = ROOT / "runs"
Z3_BIN = "/opt/homebrew/bin/z3"
TIMEOUT_MS = 60_000


def utc() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Log:
    """Timestamped log to runs/<name>.log and the screen."""

    def __init__(self, name: str):
        RUNS.mkdir(parents=True, exist_ok=True)
        self.path = RUNS / f"{name}.log"
        self.f = open(self.path, "a", encoding="utf-8")
        self(f"log file: {self.path}")

    def __call__(self, msg: str):
        line = f"{utc()} {msg}"
        print(line, flush=True)
        self.f.write(line + "\n")
        self.f.flush()


def frac_out(v) -> int | str:
    """Whole paisa as int; a fraction of a paisa as the string 'p/q'."""
    if isinstance(v, z3.RatNumRef) or isinstance(v, z3.IntNumRef):
        v = Fraction(str(v.as_fraction() if isinstance(v, z3.RatNumRef) else v.as_long()))
    v = Fraction(v)
    return int(v) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def z3_to_fraction(v) -> Fraction:
    v = z3.simplify(v)
    if z3.is_int_value(v):
        return Fraction(v.as_long())
    if z3.is_rational_value(v):
        return Fraction(v.numerator_as_long(), v.denominator_as_long())
    raise ValueError(f"not a numeral: {v}")


class TrackedSolver:
    """A z3.Solver whose rules carry clause-ID tracking literals."""

    def __init__(self, kind: str = "solver", timeout_ms: int = TIMEOUT_MS):
        self.s = z3.Optimize() if kind == "opt" else z3.Solver()
        self.s.set("timeout", timeout_ms)
        self.kind = kind
        self.tracks: dict[str, z3.BoolRef] = {}
        self.n = 0
        self.rules: list[tuple[str, z3.BoolRef]] = []   # kept for the per-input totality check
        self.facts: list[z3.BoolRef] = []

    def rule(self, clause_id: str, formula):
        """Add `formula` as a rule traced to `clause_id` (several rules may share one ID)."""
        lit = self.tracks.get(clause_id)
        if lit is None:
            lit = z3.Bool(f"rule!{clause_id}")
            self.tracks[clause_id] = lit
        self.s.add(z3.Implies(lit, formula))
        self.rules.append((clause_id, formula))

    def fact(self, formula):
        """An untracked premise (the input of a query, not a rule of law)."""
        self.s.add(formula)
        self.facts.append(formula)

    def check(self, *extra):
        t0 = time.perf_counter()
        r = self.s.check(*list(self.tracks.values()), *extra)
        return r, time.perf_counter() - t0

    def core(self) -> list[str]:
        names = []
        for c in self.s.unsat_core():
            n = str(c)
            if n.startswith("rule!"):
                names.append(n[5:])
            else:
                names.append(n)
        return sorted(names)

    def minimal_core(self) -> list[str]:
        """Deletion-based shrink of the core to a subset-minimal one."""
        core = self.core()
        lits = {name: self.tracks[name] for name in core if name in self.tracks}
        keep = dict(lits)
        for name in list(lits):
            trial = [v for k, v in keep.items() if k != name]
            others = [v for k, v in self.tracks.items() if k not in lits]
            # assume every tracked rule outside the core is OFF, so the shrink is real
            r = self.s.check(*trial, *[z3.Not(o) for o in others])
            if r == z3.unsat:
                del keep[name]
        return sorted(keep)

    def smt2(self, path: Path, comment: str = "", result=None):
        """Write a replayable SMT-LIB file: `z3 -T:60 <file>` prints sat/unsat and the model or
        the unsat core (tracking literals are named rule!<clause id>)."""
        path.parent.mkdir(parents=True, exist_ok=True)
        body = self.s.sexpr()
        lits = " ".join(v.sexpr() for v in self.tracks.values())
        tail = "(get-model)" if result == z3.sat else "(get-unsat-core)" if result == z3.unsat else ""
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"; {comment}\n(set-option :produce-unsat-cores true)\n")
            f.write(body)
            f.write(f"\n(check-sat-assuming ({lits}))\n{tail}\n")
        return path


def readings_key(r: dict) -> str:
    return json.dumps(r, sort_keys=True)


def load_jsonl(p: Path):
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]
