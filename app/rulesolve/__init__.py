"""Z3 consistency check for a single encoding of the positive, equal-priority pilot."""

from dataclasses import dataclass
import re
import subprocess

from app.rulespec.evaluate import UnsupportedRule, ground_instances
from app.rulespec.model import Atom, Norm, Rule, RuleFile


@dataclass
class Assertion:
    provision: RuleFile
    rule: Rule
    premises: tuple[Atom, ...]
    head: Atom | Norm


@dataclass
class Result:
    status: str
    core: tuple[Assertion, ...]


def _assertions(files: list[RuleFile]) -> list[Assertion]:
    """Ground validated rules over explicit facts, retaining every premise for Z3."""
    if len({rf.encoding for rf in files}) > 1:
        raise UnsupportedRule("check one encoding at a time")
    facts = set()
    priorities = set()
    for rf in files:
        for rule in rf.rules:
            if rule.unless or any(a.negated for a in rule.all_conditions()):
                raise UnsupportedRule(f"{rule.label}: exceptions and negation are unsupported")
            if isinstance(rule.head, Atom):
                if rule.conditions:
                    raise UnsupportedRule(f"{rule.label}: pilot facts must be unconditional")
                facts.add(rule.head)
            else:
                priorities.add(rf.effective_priority(rule))
    if len(priorities) > 1:
        raise UnsupportedRule("pilot norms must have equal priority")

    assertions = [
        Assertion(rf, rule, premises, head)
        for rf in files for rule in rf.rules
        for premises, head in ground_instances(rule, facts)
    ]
    return sorted(assertions, key=lambda a: (a.rule.label, str(a.head), tuple(map(str, a.premises))))


def _run(script: str) -> str:
    try:
        proc = subprocess.run(["z3", "-in", "-smt2"], input=script, text=True,
                              capture_output=True, timeout=15)
    except FileNotFoundError as exc:
        raise RuntimeError("the Z3 executable is required on PATH") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Z3 timed out") from exc
    if proc.returncode:
        raise RuntimeError(f"Z3 failed: {proc.stdout.strip()} {proc.stderr.strip()}")
    return proc.stdout.strip()


def check(files: list[RuleFile]) -> Result:
    """Check validated pilot rules and return one subset-minimal core on UNSAT."""
    assertions = _assertions(files)
    symbols = {}

    def symbol(key):
        return symbols.setdefault(key, f"b{len(symbols)}")

    constraints = []
    for i, a in enumerate(assertions):
        if isinstance(a.head, Norm):
            # O and P both require compatibility with performing the action.
            expr = symbol((a.head.agent, a.head.action))
            if a.head.modality == "F":
                expr = f"(not {expr})"
        else:
            expr = symbol(a.head)
        if a.premises:
            guard = " ".join(symbol(atom) for atom in a.premises)
            expr = f"(=> (and {guard}) {expr})"
        constraints.append(f"(assert (! {expr} :named r{i}))")

    script = "\n".join([
        "(set-option :produce-unsat-cores true)",
        "(set-option :smt.core.minimize true)",
        *(f"(declare-const {name} Bool)" for name in symbols.values()),
        *constraints, "(check-sat)", "",
    ])
    status = _run(script)
    if status == "sat":
        return Result(status, ())
    if status != "unsat":
        raise RuntimeError(f"Z3 returned {status!r}")
    # get-unsat-core is a protocol error after SAT, so request it only after UNSAT.
    response = _run(script + "(get-unsat-core)\n")
    match = re.fullmatch(r"unsat\s+\((r\d+(?:\s+r\d+)*)\)", response)
    if not match:
        raise RuntimeError(f"unexpected Z3 core: {response!r}")
    indices = sorted(int(name[1:]) for name in match[1].split())
    return Result(status, tuple(assertions[i] for i in indices))
