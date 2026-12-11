"""A small reference evaluator for validated rule sets.

This is not the solver (that is `app/rulesolve`, Z3 and clingo). It is a transparent oracle
for fixtures and tests: naive forward chaining over positive Datalog-style rules, `unless`
exceptions, and a direct-conflict check between norms. The solver backends must agree with
it on every fixture.

Semantics:
- Facts are derived to a fixpoint from rules whose head is a plain atom.
- A norm head `O|P|F(agent, action)` fires when its conditions hold; a dyadic `| given`
  is read by factual detachment (the given conditions act like `if`).
- A rule is defeated when any rule it names in `unless` fires. Defeat is recomputed until
  stable; the validator rejects `unless` cycles, so this terminates.
- Two undefeated norms on the same ground agent and action conflict when their modalities
  are O/F or P/F. A conflict is resolved when one rule has strictly higher priority,
  otherwise it is unresolved and is a finding.
- `not` in conditions is rejected here: stratified negation belongs to the ASP backend.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations

from .model import Atom, Compound, Const, Norm, Rule, RuleFile, Term, Var

CONFLICTING = {frozenset({"O", "F"}), frozenset({"P", "F"})}
MAX_ROUNDS = 10_000


class UnsupportedRule(ValueError):
    pass


@dataclass(frozen=True)
class Conclusion:
    label: str
    file_id: str
    priority: int
    norm: Norm

    def __str__(self) -> str:
        return f"{self.norm} [{self.label}, priority {self.priority}]"


@dataclass(frozen=True)
class Conflict:
    first: Conclusion
    second: Conclusion
    winner: str | None  # label of the prevailing rule, None when unresolved

    @property
    def resolved(self) -> bool:
        return self.winner is not None

    @property
    def labels(self) -> frozenset[str]:
        return frozenset({self.first.label, self.second.label})

    def __str__(self) -> str:
        state = f"resolved for {self.winner}" if self.resolved else "UNRESOLVED"
        return f"{self.first}  vs  {self.second}: {state}"


@dataclass
class Evaluation:
    facts: set[Atom] = field(default_factory=set)
    norms: list[Conclusion] = field(default_factory=list)
    defeated: set[str] = field(default_factory=set)
    conflicts: list[Conflict] = field(default_factory=list)

    @property
    def unresolved(self) -> list[Conflict]:
        return [c for c in self.conflicts if not c.resolved]


# --------------------------------------------------------------------------- unification


def _walk(term: Term, subst: dict[str, Term]) -> Term:
    while isinstance(term, Var) and term.name in subst:
        term = subst[term.name]
    return term


def _unify(pattern: Term, value: Term, subst: dict[str, Term]) -> dict[str, Term] | None:
    pattern = _walk(pattern, subst)
    if isinstance(pattern, Var):
        return {**subst, pattern.name: value}
    if isinstance(pattern, Const):
        return subst if pattern == value else None
    if not (isinstance(value, Compound) and value.functor == pattern.functor and len(value.args) == len(pattern.args)):
        return None
    for p, v in zip(pattern.args, value.args):
        subst = _unify(p, v, subst)
        if subst is None:
            return None
    return subst


def _ground(term: Term, subst: dict[str, Term]) -> Term:
    term = _walk(term, subst)
    if isinstance(term, Compound):
        return Compound(term.functor, tuple(_ground(a, subst) for a in term.args))
    return term


def _ground_atom(atom: Atom, subst: dict[str, Term]) -> Atom:
    return Atom(atom.predicate, tuple(_ground(a, subst) for a in atom.args), atom.negated)


def _solve(conditions: tuple[Atom, ...], facts: set[Atom], subst: dict[str, Term]):
    if not conditions:
        yield subst
        return
    first, rest = conditions[0], conditions[1:]
    for fact in facts:
        if fact.predicate != first.predicate or len(fact.args) != len(first.args):
            continue
        s: dict[str, Term] | None = subst
        for p, v in zip(first.args, fact.args):
            s = _unify(p, v, s)
            if s is None:
                break
        if s is not None:
            yield from _solve(rest, facts, s)


# --------------------------------------------------------------------------- evaluation


def ground_instances(rule: Rule, facts: set[Atom]):
    """Yield each ground premise tuple and head matching the supplied positive facts."""
    for subst in _solve(rule.all_conditions(), facts, {}):
        premises = tuple(_ground_atom(a, subst) for a in rule.all_conditions())
        head = rule.head
        if isinstance(head, Norm):
            yield premises, Norm(
                head.modality,
                _ground(head.agent, subst),
                _ground(head.action, subst),
                tuple(_ground_atom(a, subst) for a in head.given),
            )
        else:
            yield premises, _ground_atom(head, subst)


def _fixpoint(rules: list[tuple[RuleFile, Rule]]):
    facts: set[Atom] = set()
    norms: dict[tuple[str, Norm], tuple[RuleFile, Rule]] = {}
    fired: set[str] = set()
    for _ in range(MAX_ROUNDS):
        changed = False
        for rf, rule in rules:
            for _, ground in list(ground_instances(rule, facts)):
                fired.add(rule.label)
                if isinstance(ground, Norm):
                    if (rule.label, ground) not in norms:
                        norms[(rule.label, ground)] = (rf, rule)
                        changed = True
                elif ground not in facts:
                    facts.add(ground)
                    changed = True
        if not changed:
            return facts, norms, fired
    raise RuntimeError(f"no fixpoint after {MAX_ROUNDS} rounds (recursive term growth?)")


def evaluate(files: list[RuleFile]) -> Evaluation:
    rules = [(rf, rule) for rf in files for rule in rf.rules]
    for rf, rule in rules:
        if any(a.negated for a in rule.all_conditions()):
            raise UnsupportedRule(f"{rf.where()}: rule {rule.label} uses 'not'; use the ASP backend")

    defeated: set[str] = set()
    for _ in range(len(rules) + 2):
        facts, norms, fired = _fixpoint([(rf, r) for rf, r in rules if r.label not in defeated])
        now = {r.label for _, r in rules if any(u in fired for u in r.unless)}
        if now == defeated:
            break
        defeated = now
    else:
        raise RuntimeError("defeat did not stabilise; check the 'unless' graph for cycles")

    conclusions = [
        Conclusion(rule.label, rf.id, rf.effective_priority(rule), norm)
        for (label, norm), (rf, rule) in sorted(norms.items(), key=lambda kv: (kv[0][0], str(kv[0][1])))
    ]
    conflicts: list[Conflict] = []
    for a, b in combinations(conclusions, 2):
        if (a.norm.agent, a.norm.action) != (b.norm.agent, b.norm.action):
            continue
        if frozenset({a.norm.modality, b.norm.modality}) not in CONFLICTING:
            continue
        winner = None
        if a.priority != b.priority:
            winner = a.label if a.priority > b.priority else b.label
        conflicts.append(Conflict(a, b, winner))
    return Evaluation(facts=facts, norms=conclusions, defeated=defeated, conflicts=conflicts)
