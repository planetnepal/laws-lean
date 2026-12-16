"""Shared helpers for the Z3 fiscal checker: a solver whose rules carry clause-ID tracking literals,
exact rational output, and the totality check.

Ported from the method pilot's Z3 arm (experiments/method-pilot/z3/amend-fy2083-84/src/common.py).
Every rule of law is added with `TrackedSolver.rule(clause_id, formula)`, so an unsat core names
clause IDs; inputs of a query are added with `fact`.
"""

from __future__ import annotations

import datetime as dt
from fractions import Fraction
from pathlib import Path
import sys
import time

import z3

TIMEOUT_MS = 60_000
LOG_FILE: Path | None = None


def log(msg: str, tag: str = "z3") -> None:
    line = f"{dt.datetime.now(dt.UTC):%FT%TZ} {tag}: {msg}"
    print(line, file=sys.stderr, flush=True)
    if LOG_FILE is not None:
        with LOG_FILE.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def frac_out(v) -> int | str:
    """Whole paisa as int; a fraction of a paisa as the string 'p/q' (the signed case format)."""
    v = Fraction(v)
    return int(v) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def z3_to_fraction(v) -> Fraction:
    v = z3.simplify(v)
    if z3.is_int_value(v):
        return Fraction(v.as_long())
    if z3.is_rational_value(v):
        return Fraction(v.numerator_as_long(), v.denominator_as_long())
    raise ValueError(f"not a numeral: {v}")


def Q(fr: Fraction):
    return z3.RealVal(f"{fr.numerator}/{fr.denominator}")


class TrackedSolver:
    """A z3.Solver (or Optimize) whose rules carry clause-ID tracking literals."""

    def __init__(self, kind: str = "solver", timeout_ms: int = TIMEOUT_MS):
        self.s = z3.Optimize() if kind == "opt" else z3.Solver()
        self.s.set("timeout", timeout_ms)
        self.tracks: dict[str, z3.BoolRef] = {}
        self.rules: list[tuple[str, z3.BoolRef]] = []   # kept for the totality check
        self.facts: list[z3.BoolRef] = []
        self.cand: list[tuple] = []     # (output, term): an explicit answer, for the constructive totality check

    def rule(self, clause_id: str, formula) -> None:
        lit = self.tracks.get(clause_id)
        if lit is None:
            lit = self.tracks[clause_id] = z3.Bool(f"rule!{clause_id}")
        self.s.add(z3.Implies(lit, formula))
        self.rules.append((clause_id, formula))

    def fact(self, formula) -> None:
        self.s.add(formula)
        self.facts.append(formula)

    def check(self, *extra):
        return self.s.check(*self.tracks.values(), *extra)

    def core(self) -> list[str]:
        return sorted(str(c)[5:] if str(c).startswith("rule!") else str(c) for c in self.s.unsat_core())

    def minimal_core(self) -> list[str]:
        """Deletion-based shrink of the unsat core to a subset-minimal one."""
        core = [n for n in self.core() if n in self.tracks]
        keep = list(core)
        others = [v for k, v in self.tracks.items() if k not in core]
        for name in core:
            trial = [self.tracks[k] for k in keep if k != name]
            if self.s.check(*trial, *[z3.Not(o) for o in others]) == z3.unsat:
                keep.remove(name)
        return sorted(keep)


def _guarded_terms(ts: TrackedSolver, outs: list) -> dict | None:
    """Read each output's candidate value off rules of the form `guard -> out == term` or `out == term`;
    None when some rule has another shape (the constructive check then does not apply)."""
    cand = {o.get_id(): [] for o in outs}
    for _, f in ts.rules:
        g, body = (f.arg(0), f.arg(1)) if z3.is_implies(f) else (z3.BoolVal(True), f)
        if not (z3.is_eq(body) and body.arg(0).get_id() in cand):
            return None
        cand[body.arg(0).get_id()].append((g, body.arg(1)))
    return cand


def totality(ts: TrackedSolver, outs: list, answers: list, inputs: list, timeout_ms: int = TIMEOUT_MS) -> dict:
    """Does every input have exactly one answer?

    total:  no input (satisfying the facts) leaves the rules without a model for the outputs. First
            constructively: an explicit answer (terms the slice supplies in `ts.cand`, or each output's
            If-chain over its guarded rules) is substituted and an input breaking a rule is searched for
            (quantifier-free; unsat proves totality). If that answer fails somewhere, Z3 is asked
            `exists inputs. forall outs. not rules`, whose model is an input with no answer at all.
    unique: no input has two models whose answers differ (two copies of every output, same inputs;
            `answers` are the outputs a case reports, such as the final tax; helper terms may vary).
    A failing check comes with a witness input. The pilot showed a property can hold vacuously when
    edited rules contradict; this check makes that visible.
    """
    t0 = time.perf_counter()
    rules = z3.And([f for _, f in ts.rules])

    def constructive(pairs):
        for _ in range(len(pairs) + 1):              # outputs refer to each other acyclically
            pairs = [(o, z3.substitute(t, *pairs)) for o, t in pairs]
        c = z3.Solver()
        c.set("timeout", timeout_ms)
        c.add(*ts.facts, z3.Not(z3.substitute(rules, *pairs)))
        return c.check(), c

    # 1. an explicit answer for every input: the terms the slice supplies, or else each output's If-chain
    #    over its guarded rules. If it satisfies every rule for every input, the rules are total. If it
    #    fails, that proves nothing by itself, so Z3 is asked directly.
    pairs, method = list(ts.cand), "constructive (explicit answer terms)"
    if not pairs:
        cand = _guarded_terms(ts, outs)
        if cand is not None:
            for o in outs:
                t = z3.RealVal(0) if o.sort() == z3.RealSort() else z3.IntVal(0)
                for g, term in reversed(cand[o.get_id()]):
                    t = z3.If(g, term, t)
                pairs.append((o, t))
            method = "constructive (If-chains of the guarded rules)"
    r, s = constructive(pairs) if pairs else (z3.unknown, None)
    if r == z3.sat:
        # the explicit answer breaks a rule at this input; does the input have any answer at all?
        m = s.model()
        at = [i == m.eval(i, model_completion=True) for i in inputs]
        c = z3.Solver()
        c.set("timeout", timeout_ms)
        c.add(*ts.facts, rules, *at)
        if c.check() == z3.unsat:
            method += "; the input where it fails has no answer"
        else:
            r = z3.unknown
    elif r != z3.unsat:
        r = z3.unknown
    # 2. exists inputs with no outputs satisfying the rules (sat gives the witness input)
    if r == z3.unknown:
        s = z3.Solver()
        s.set("timeout", timeout_ms)
        s.add(*ts.facts, z3.ForAll(outs, z3.Not(rules)) if outs else z3.Not(rules))   # no outputs: the rules alone
        r, method = s.check(), "exists-forall"
    witness = {str(i): str(s.model().eval(i, model_completion=True)) for i in inputs} if r == z3.sat else None

    # uniqueness: a second copy of every output, constrained by the same rules
    copy = [(o, z3.Const(f"{o}!2", o.sort())) for o in outs]
    u = z3.Solver()
    u.set("timeout", timeout_ms)
    u.add(*ts.facts, rules, z3.substitute(rules, *copy), z3.Or([a != c for a, c in copy if any(a.eq(x) for x in answers)]))
    ru = u.check()
    uwit = None
    if ru == z3.sat:
        m = u.model()
        uwit = {str(i): str(m.eval(i, model_completion=True)) for i in inputs}
        uwit["differs"] = {str(o): [str(m.eval(o, model_completion=True)), str(m.eval(c, model_completion=True))]
                           for o, c in copy if any(o.eq(x) for x in answers)}
    verdict = lambda x: True if x == z3.unsat else False if x == z3.sat else None  # noqa: E731
    return {"total": verdict(r), "unique": verdict(ru),
            "method": method, "no_answer_for": witness, "two_answers_for": uwit,
            "time_s": round(time.perf_counter() - t0, 3)}
