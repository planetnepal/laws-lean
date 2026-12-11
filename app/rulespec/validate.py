"""Validate parsed `.rule` files, one at a time and as a corpus.

The validator never stops at the first problem: it returns every issue it finds so an
encoder (human or LLM) can fix a file in one pass.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .model import (
    AUTHORS,
    ENCODINGS,
    KINDS,
    PRIORITY_MAX,
    PRIORITY_MIN,
    SCHEMA_VERSION,
    STATUSES,
    Norm,
    RuleFile,
    atom_vars,
    term_vars,
)
from .parser import RuleSpecError, parse_file

ID_RE = re.compile(r"^[a-z][a-z0-9]*(\.[a-z0-9][a-z0-9_-]*)+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

HEADER_KEYS = {
    "schema",
    "id",
    "title",
    "encoding",
    "status",
    "priority",
    "kind",
    "notes",
    "derived_from",
    "source",
    "provenance",
    "signoff",
}
REQUIRED_HEADER = ("schema", "id", "encoding", "status", "priority", "source")
SOURCE_KEYS = {"corpus", "document", "version", "clause", "span", "text", "language", "translation", "verified"}
REQUIRED_SOURCE = ("corpus", "document", "version", "clause", "span", "text")
PROVENANCE_KEYS = {"author", "model", "prompt", "date"}
SIGNOFF_KEYS = {"by", "date", "note"}


@dataclass(frozen=True)
class Issue:
    severity: str  # "error" | "warning"
    code: str
    message: str
    path: str | None = None
    line: int | None = None

    def __str__(self) -> str:
        where = self.path or "<rule>"
        if self.line:
            where += f":{self.line}"
        return f"{where}: {self.severity}[{self.code}] {self.message}"


def is_priority(value) -> bool:
    return type(value) is int and PRIORITY_MIN <= value <= PRIORITY_MAX


def has_errors(issues: list[Issue]) -> bool:
    return any(i.severity == "error" for i in issues)


# --------------------------------------------------------------------------- one file


def validate_file(rf: RuleFile) -> list[Issue]:
    issues: list[Issue] = []
    where = rf.where()

    def err(code: str, message: str, line: int | None = None) -> None:
        issues.append(Issue("error", code, message, where, line))

    h = rf.header
    for key in sorted(set(h) - HEADER_KEYS):
        err("header-unknown-key", f"unknown header key {key!r}")
    for key in REQUIRED_HEADER:
        if key not in h:
            err(f"{key}-missing" if key == "source" else "header-missing-key", f"header needs {key!r}")

    if "schema" in h and h["schema"] != SCHEMA_VERSION:
        err("schema", f"schema must be {SCHEMA_VERSION!r}, found {h['schema']!r}")
    if "id" in h and not (isinstance(h["id"], str) and ID_RE.match(h["id"])):
        err("id", f"id {h['id']!r} must be dotted lowercase, e.g. 'np.constitution.art57.1'")
    if "encoding" in h and h["encoding"] not in ENCODINGS:
        err("encoding", f"unknown encoding {h['encoding']!r} (expected one of {', '.join(ENCODINGS)})")
    if "status" in h and h["status"] not in STATUSES:
        err("status", f"unknown status {h['status']!r} (expected one of {', '.join(STATUSES)})")
    if "priority" in h and not is_priority(h["priority"]):
        err("priority", f"priority must be an integer {PRIORITY_MIN}..{PRIORITY_MAX}, found {h['priority']!r}")
    if "kind" in h and h["kind"] not in KINDS:
        err("kind", f"unknown kind {h['kind']!r} (expected one of {', '.join(KINDS)})")
    for key in ("title", "notes", "derived_from"):
        if key in h and not isinstance(h[key], str):
            err("header-type", f"{key!r} must be a string")

    source = h.get("source")
    if "source" in h and not isinstance(source, dict):
        err("source-missing", "[source] must be a table")
        source = None
    if isinstance(source, dict):
        _validate_source(source, err)

    provenance = h.get("provenance", {})
    if not isinstance(provenance, dict):
        err("provenance", "[provenance] must be a table")
        provenance = {}
    for key in sorted(set(provenance) - PROVENANCE_KEYS):
        err("provenance", f"unknown [provenance] key {key!r}")
    author = provenance.get("author")
    if provenance and author not in AUTHORS:
        err("provenance", f"provenance.author must be one of {', '.join(AUTHORS)}, found {author!r}")
    if author == "llm" and not isinstance(provenance.get("model"), str):
        err("provenance", "LLM-authored rules name the model in provenance.model")

    signoff = h.get("signoff")
    if signoff is not None:
        if not isinstance(signoff, dict):
            err("signoff", "[signoff] must be a table")
            signoff = None
        else:
            for key in sorted(set(signoff) - SIGNOFF_KEYS):
                err("signoff", f"unknown [signoff] key {key!r}")
            if not isinstance(signoff.get("by"), str) or not signoff.get("by"):
                err("signoff", "signoff.by names the reviewer")
            if not (isinstance(signoff.get("date"), str) and DATE_RE.match(signoff["date"])):
                err("signoff", "signoff.date must be YYYY-MM-DD")

    status = h.get("status")
    if status == "llm-suggested" and author != "llm":
        err("status", "status 'llm-suggested' requires provenance.author = 'llm'")
    if author == "llm" and status == "draft":
        err("status", "LLM output stays 'llm-suggested' until a human signs it off")
    if status == "formal":
        if signoff is None:
            err("status", "status 'formal' requires a [signoff] by a human reviewer")
        if not (isinstance(source, dict) and source.get("verified") is True):
            err("status", "status 'formal' requires source.verified = true (text checked against the official corpus)")

    _validate_body(rf, err)
    return issues


def _validate_source(source: dict, err) -> None:
    for key in sorted(set(source) - SOURCE_KEYS):
        err("source-unknown-key", f"unknown [source] key {key!r}")
    for key in REQUIRED_SOURCE:
        if key not in source:
            err("span-missing" if key == "span" else "source-missing-key", f"[source] needs {key!r}")
    for key in ("corpus", "document", "version", "clause", "text", "language", "translation"):
        if key in source and not isinstance(source[key], str):
            err("source-type", f"source.{key} must be a string")
    if "version" in source and isinstance(source["version"], str) and not DATE_RE.match(source["version"]):
        err("source-type", "source.version must be the dated corpus version, YYYY-MM-DD")
    if "verified" in source and not isinstance(source["verified"], bool):
        err("source-type", "source.verified must be true or false")
    if isinstance(source.get("text"), str) and not source["text"].strip():
        err("source-text", "source.text must quote the clause, not be empty")

    if "span" not in source:
        return
    span = source["span"]
    if not (isinstance(span, list) and len(span) == 2 and all(type(v) is int for v in span)):
        err("span", f"source.span must be [start, end] character offsets, found {span!r}")
        return
    start, end = span
    if start < 0 or end <= start:
        err("span", f"source.span needs 0 <= start < end, found [{start}, {end}]")
        return
    text = source.get("text")
    if isinstance(text, str) and len(text) != end - start:
        err("span-text-mismatch", f"source.span covers {end - start} characters but source.text has {len(text)}")


def _validate_body(rf: RuleFile, err) -> None:
    if not rf.rules:
        err("body-empty", "the body has no rules")
        return
    seen: dict[str, int | None] = {}
    for rule in rf.rules:
        if rule.label in seen:
            err("label-duplicate", f"rule label {rule.label!r} already used on line {seen[rule.label]}", rule.line)
        seen[rule.label] = rule.line
        if rule.priority is not None and not is_priority(rule.priority):
            err("priority", f"rule priority must be {PRIORITY_MIN}..{PRIORITY_MAX}, found {rule.priority}", rule.line)
        if rule.label in rule.unless:
            err("unless-self", f"rule {rule.label} cannot be an exception to itself", rule.line)

        head = rule.head
        if isinstance(head, Norm):
            if rf.encoding == "deontic" and head.given:
                err("encoding-form", "deontic encoding uses 'if' for conditions, not 'O(a, b | c)'", rule.line)
            if rf.encoding == "dyadic" and rule.conditions:
                err("encoding-form", "dyadic encoding puts conditions inside the norm: 'O(a, b | c)', not 'if'", rule.line)

        positive: set[str] = set()
        for atom in rule.all_conditions():
            if not atom.negated:
                positive |= atom_vars(atom)
        if isinstance(head, Norm):
            head_vars = term_vars(head.agent) | term_vars(head.action)
        else:
            head_vars = atom_vars(head)
        unbound = head_vars - positive
        if unbound:
            err("unsafe-variable", f"head variable(s) {', '.join(sorted(unbound))} not bound by a positive condition", rule.line)
        for atom in rule.all_conditions():
            if atom.negated and atom_vars(atom) - positive:
                err("unsafe-variable", f"variables in '{atom}' must also appear in a positive condition", rule.line)


# --------------------------------------------------------------------------- corpus


def validate_corpus(files: list[RuleFile]) -> list[Issue]:
    issues: list[Issue] = []
    for rf in files:
        issues.extend(validate_file(rf))

    for encoding in ENCODINGS:
        group = [rf for rf in files if rf.encoding == encoding]
        ids: dict[str, RuleFile] = {}
        labels: dict[str, RuleFile] = {}
        for rf in group:
            if rf.id in ids:
                issues.append(Issue("error", "id-duplicate", f"id {rf.id!r} ({encoding}) also in {ids[rf.id].where()}", rf.where()))
            ids.setdefault(rf.id, rf)
            for rule in rf.rules:
                if rule.label in labels and labels[rule.label] is not rf:
                    issues.append(
                        Issue("error", "label-duplicate", f"rule label {rule.label!r} ({encoding}) also in {labels[rule.label].where()}", rf.where(), rule.line)
                    )
                labels.setdefault(rule.label, rf)

        graph: dict[str, tuple[str, ...]] = {}
        for rf in group:
            for rule in rf.rules:
                graph[rule.label] = rule.unless
                for target in rule.unless:
                    if target not in labels:
                        issues.append(Issue("error", "unless-unknown", f"rule {rule.label} yields to unknown rule {target!r}", rf.where(), rule.line))
        for cycle in _cycles(graph):
            issues.append(Issue("error", "unless-cycle", f"exceptions form a cycle: {' -> '.join(cycle)} ({encoding})"))
    return issues


def _cycles(graph: dict[str, tuple[str, ...]]) -> list[list[str]]:
    """Return one representative path per cycle in the `unless` graph (self-loops excluded)."""
    found: list[list[str]] = []
    seen_sets: set[frozenset[str]] = set()
    state: dict[str, int] = {}  # 1 = on stack, 2 = done
    stack: list[str] = []

    def visit(node: str) -> None:
        state[node] = 1
        stack.append(node)
        for nxt in graph.get(node, ()):
            if nxt == node or nxt not in graph:
                continue
            if state.get(nxt) == 1:
                cycle = stack[stack.index(nxt) :] + [nxt]
                key = frozenset(cycle)
                if key not in seen_sets:
                    seen_sets.add(key)
                    found.append(cycle)
            elif state.get(nxt) is None:
                visit(nxt)
        stack.pop()
        state[node] = 2

    for node in sorted(graph):
        if node not in state:
            visit(node)
    return found


# --------------------------------------------------------------------------- loading


def load_file(path: Path | str) -> tuple[RuleFile | None, list[Issue]]:
    try:
        rf = parse_file(path)
    except RuleSpecError as exc:
        return None, [Issue("error", "parse", exc.message, str(exc.path or path), exc.line)]
    return rf, validate_file(rf)


def rule_paths(paths: list[Path | str]) -> list[Path]:
    out: list[Path] = []
    for p in map(Path, paths):
        out.extend(sorted(p.rglob("*.rule")) if p.is_dir() else [p])
    return out


def load_corpus(paths: list[Path | str] | Path | str) -> tuple[list[RuleFile], list[Issue]]:
    if isinstance(paths, (str, Path)):
        paths = [paths]
    files: list[RuleFile] = []
    issues: list[Issue] = []
    for path in rule_paths(paths):
        try:
            files.append(parse_file(path))
        except RuleSpecError as exc:
            issues.append(Issue("error", "parse", exc.message, str(exc.path or path), exc.line))
    return files, issues + validate_corpus(files)
