"""Data model for `.rule` files.

A `.rule` file holds one provision: a TOML header (identity, source span, encoding,
priority, status) and a body of one or more labelled rules. The header is kept as the
raw TOML dictionary so the validator can report every problem in it, not just the first.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Union

SCHEMA_VERSION = "laws-lean/rule@0"

ENCODINGS = ("deontic", "dyadic")
STATUSES = ("llm-suggested", "draft", "formal", "dismissed")
KINDS = (
    "competence",
    "procedure",
    "deadline",
    "definition",
    "exception",
    "open-textured-right",
)
AUTHORS = ("human", "llm")
MODALITIES = ("O", "P", "F")  # obligatory, permitted, forbidden
PRIORITY_MIN = 0
PRIORITY_MAX = 1000


@dataclass(frozen=True)
class Var:
    name: str

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Const:
    name: str

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Compound:
    functor: str
    args: tuple["Term", ...]

    def __str__(self) -> str:
        return f"{self.functor}({', '.join(str(a) for a in self.args)})"


Term = Union[Var, Const, Compound]


@dataclass(frozen=True)
class Atom:
    predicate: str
    args: tuple[Term, ...] = ()
    negated: bool = False

    def __str__(self) -> str:
        core = self.predicate
        if self.args:
            core += f"({', '.join(str(a) for a in self.args)})"
        return f"not {core}" if self.negated else core


@dataclass(frozen=True)
class Norm:
    """A deontic head: `O|P|F(agent, action)`, or dyadic `O(agent, action | given...)`."""

    modality: str
    agent: Term
    action: Term
    given: tuple[Atom, ...] = ()

    def __str__(self) -> str:
        inner = f"{self.agent}, {self.action}"
        if self.given:
            inner += " | " + ", ".join(str(a) for a in self.given)
        return f"{self.modality}({inner})"


Head = Union[Atom, Norm]


@dataclass(frozen=True)
class Rule:
    label: str
    head: Head
    conditions: tuple[Atom, ...] = ()
    unless: tuple[str, ...] = ()
    priority: int | None = None  # None: inherit the file priority
    line: int | None = None

    def all_conditions(self) -> tuple[Atom, ...]:
        """`if` conditions plus a dyadic head's `| given` conditions."""
        given = self.head.given if isinstance(self.head, Norm) else ()
        return self.conditions + given


@dataclass
class RuleFile:
    header: dict
    rules: list[Rule] = field(default_factory=list)
    path: Path | None = None

    @property
    def id(self) -> str | None:
        return self.header.get("id")

    @property
    def encoding(self) -> str | None:
        return self.header.get("encoding")

    @property
    def status(self) -> str | None:
        return self.header.get("status")

    @property
    def priority(self) -> int | None:
        value = self.header.get("priority")
        return value if type(value) is int else None

    def effective_priority(self, rule: Rule) -> int | None:
        return rule.priority if rule.priority is not None else self.priority

    def where(self) -> str:
        return str(self.path) if self.path else f"<{self.id or 'unnamed'}>"


def term_vars(term: Term) -> set[str]:
    if isinstance(term, Var):
        return {term.name}
    if isinstance(term, Compound):
        out: set[str] = set()
        for arg in term.args:
            out |= term_vars(arg)
        return out
    return set()


def atom_vars(atom: Atom) -> set[str]:
    out: set[str] = set()
    for arg in atom.args:
        out |= term_vars(arg)
    return out
