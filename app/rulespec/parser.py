"""Parse and print `.rule` files.

Layout::

    +++
    <TOML header>
    +++
    <rule body>

Body grammar (line oriented, `#` starts a comment)::

    rule <label>
      priority <int>              # optional, overrides the header priority
      if <atom>, <atom>, ...      # optional, may repeat (conjunction)
      then <head>                 # exactly one
      unless <label>, ...         # optional: this rule yields if any of these fire

    head  := atom | MOD "(" term "," term [ "|" atom {"," atom} ] ")"   MOD in O P F
    atom  := ["not"] pred [ "(" term {"," term} ")" ]                    pred is lowercase
    term  := Var | const | int | functor "(" term {"," term} ")"         Var starts uppercase or _
"""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

from .model import MODALITIES, Atom, Compound, Const, Head, Norm, Rule, RuleFile, Term, Var

FENCE = "+++"
LABEL_RE = re.compile(r"^[a-z][a-z0-9_]*$")
_TOKEN = re.compile(r"\s*(?:(?P<int>-?\d+)|(?P<ident>[A-Za-z_][A-Za-z0-9_]*)|(?P<punct>[(),|]))")
_KEYWORDS = ("rule", "priority", "if", "then", "unless")


class RuleSpecError(ValueError):
    """A file that cannot be parsed. Carries the path and 1-based line."""

    def __init__(self, message: str, path: Path | str | None = None, line: int | None = None):
        self.message = message
        self.path = path
        self.line = line
        where = f"{path or '<text>'}:{line}" if line else f"{path or '<text>'}"
        super().__init__(f"{where}: {message}")


# --------------------------------------------------------------------------- tokens


class _Cursor:
    def __init__(self, text: str, path, line: int):
        self.path, self.line = path, line
        self.tokens: list[tuple[str, str]] = []
        pos = 0
        text = text.rstrip()
        while pos < len(text):
            m = _TOKEN.match(text, pos)
            if not m or m.end() == pos:
                raise RuleSpecError(f"unexpected character {text[pos:].strip()[:1]!r}", path, line)
            kind = m.lastgroup
            self.tokens.append((kind, m.group(kind)))
            pos = m.end()
        self.i = 0

    def peek(self, offset: int = 0) -> tuple[str, str] | None:
        j = self.i + offset
        return self.tokens[j] if j < len(self.tokens) else None

    def peek_value(self, offset: int = 0) -> str | None:
        tok = self.peek(offset)
        return tok[1] if tok else None

    def take(self) -> tuple[str, str]:
        tok = self.peek()
        if tok is None:
            raise self.error("unexpected end of line")
        self.i += 1
        return tok

    def expect(self, value: str) -> None:
        tok = self.take()
        if tok[1] != value:
            raise self.error(f"expected {value!r}, found {tok[1]!r}")

    def done(self) -> bool:
        return self.i >= len(self.tokens)

    def expect_end(self) -> None:
        if not self.done():
            raise self.error(f"unexpected {self.peek_value()!r}")

    def error(self, message: str) -> RuleSpecError:
        return RuleSpecError(message, self.path, self.line)


def _is_var(name: str) -> bool:
    return name[0].isupper() or name[0] == "_"


def _parse_term(cur: _Cursor) -> Term:
    kind, value = cur.take()
    if kind == "int":
        return Const(value)
    if kind != "ident":
        raise cur.error(f"expected a term, found {value!r}")
    if _is_var(value):
        if cur.peek_value() == "(":
            raise cur.error(f"variable {value} cannot take arguments")
        return Var(value)
    if cur.peek_value() == "(":
        return Compound(value, _parse_args(cur))
    return Const(value)


def _parse_args(cur: _Cursor) -> tuple[Term, ...]:
    cur.expect("(")
    args = [_parse_term(cur)]
    while cur.peek_value() == ",":
        cur.take()
        args.append(_parse_term(cur))
    cur.expect(")")
    return tuple(args)


def _parse_atom(cur: _Cursor) -> Atom:
    negated = False
    if cur.peek_value() == "not" and cur.peek(1) and cur.peek(1)[0] == "ident":
        cur.take()
        negated = True
    kind, name = cur.take()
    if kind != "ident":
        raise cur.error(f"expected a predicate, found {name!r}")
    if not name[0].islower():
        raise cur.error(f"predicate {name!r} must start with a lowercase letter")
    if name == "not":
        raise cur.error("'not' is reserved")
    args = _parse_args(cur) if cur.peek_value() == "(" else ()
    return Atom(name, args, negated)


def _parse_atoms(cur: _Cursor) -> tuple[Atom, ...]:
    atoms = [_parse_atom(cur)]
    while cur.peek_value() == ",":
        cur.take()
        atoms.append(_parse_atom(cur))
    return tuple(atoms)


def parse_atoms(text: str, path=None, line: int | None = None) -> tuple[Atom, ...]:
    cur = _Cursor(text, path, line)
    atoms = _parse_atoms(cur)
    cur.expect_end()
    return atoms


def parse_head(text: str, path=None, line: int | None = None) -> Head:
    cur = _Cursor(text, path, line)
    if cur.peek_value() in MODALITIES and cur.peek_value(1) == "(":
        modality = cur.take()[1]
        cur.expect("(")
        agent = _parse_term(cur)
        cur.expect(",")
        action = _parse_term(cur)
        given: tuple[Atom, ...] = ()
        if cur.peek_value() == "|":
            cur.take()
            given = _parse_atoms(cur)
        cur.expect(")")
        head: Head = Norm(modality, agent, action, given)
    else:
        head = _parse_atom(cur)
        if head.negated:
            raise cur.error("a rule head cannot be negated")
    cur.expect_end()
    return head


# --------------------------------------------------------------------------- body


def _parse_body(lines: list[str], first_line: int, path) -> list[Rule]:
    rules: list[Rule] = []
    current: dict | None = None

    def flush() -> None:
        if current is None:
            return
        if current["head"] is None:
            raise RuleSpecError(f"rule {current['label']} has no 'then' line", path, current["line"])
        rules.append(
            Rule(
                label=current["label"],
                head=current["head"],
                conditions=tuple(current["conditions"]),
                unless=tuple(current["unless"]),
                priority=current["priority"],
                line=current["line"],
            )
        )

    for offset, raw in enumerate(lines):
        lineno = first_line + offset
        text = raw.split("#", 1)[0].strip()
        if not text:
            continue
        keyword, _, rest = text.partition(" ")
        rest = rest.strip()
        if keyword not in _KEYWORDS:
            raise RuleSpecError(f"unknown keyword {keyword!r} (expected one of {', '.join(_KEYWORDS)})", path, lineno)
        if keyword == "rule":
            flush()
            if not LABEL_RE.match(rest):
                raise RuleSpecError(f"bad rule label {rest!r} (lowercase letters, digits, _)", path, lineno)
            current = {"label": rest, "head": None, "conditions": [], "unless": [], "priority": None, "line": lineno}
            continue
        if current is None:
            raise RuleSpecError(f"{keyword!r} before any 'rule' line", path, lineno)
        if not rest:
            raise RuleSpecError(f"{keyword!r} needs a value", path, lineno)
        if keyword == "priority":
            if current["priority"] is not None:
                raise RuleSpecError("priority given twice", path, lineno)
            if not re.fullmatch(r"-?\d+", rest):
                raise RuleSpecError(f"priority must be an integer, found {rest!r}", path, lineno)
            current["priority"] = int(rest)
        elif keyword == "if":
            current["conditions"].extend(parse_atoms(rest, path, lineno))
        elif keyword == "then":
            if current["head"] is not None:
                raise RuleSpecError("a rule has exactly one 'then'", path, lineno)
            current["head"] = parse_head(rest, path, lineno)
        elif keyword == "unless":
            for label in (part.strip() for part in rest.split(",")):
                if not LABEL_RE.match(label):
                    raise RuleSpecError(f"bad label {label!r} in 'unless'", path, lineno)
                current["unless"].append(label)
    flush()
    return rules


# --------------------------------------------------------------------------- file


def parse_text(text: str, path: Path | str | None = None) -> RuleFile:
    lines = text.splitlines()
    if not lines or lines[0].strip() != FENCE:
        raise RuleSpecError(f"a .rule file starts with a {FENCE!r} header fence", path, 1)
    try:
        close = next(i for i in range(1, len(lines)) if lines[i].strip() == FENCE)
    except StopIteration:
        raise RuleSpecError(f"header is not closed with {FENCE!r}", path, 1) from None
    try:
        header = tomllib.loads("\n".join(lines[1:close]))
    except tomllib.TOMLDecodeError as exc:
        raise RuleSpecError(f"header is not valid TOML: {exc}", path, 2) from None
    rules = _parse_body(lines[close + 1 :], close + 2, path)
    return RuleFile(header=header, rules=rules, path=Path(path) if path else None)


def parse_file(path: Path | str) -> RuleFile:
    path = Path(path)
    return parse_text(path.read_text(encoding="utf-8"), path)


# --------------------------------------------------------------------------- printing


def _toml_value(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list):
        return "[" + ", ".join(_toml_value(v) for v in value) + "]"
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{k} = {_toml_value(v)}" for k, v in value.items()) + " }"
    raise TypeError(f"cannot write {type(value).__name__} to a .rule header")


def dump_header(header: dict) -> str:
    out = [f"{k} = {_toml_value(v)}" for k, v in header.items() if not isinstance(v, dict)]
    for key, table in header.items():
        if isinstance(table, dict):
            out.append("")
            out.append(f"[{key}]")
            out.extend(f"{k} = {_toml_value(v)}" for k, v in table.items())
    return "\n".join(out)


def dump_rule(rule: Rule) -> str:
    out = [f"rule {rule.label}"]
    if rule.priority is not None:
        out.append(f"  priority {rule.priority}")
    if rule.conditions:
        out.append("  if " + ", ".join(str(a) for a in rule.conditions))
    out.append(f"  then {rule.head}")
    if rule.unless:
        out.append("  unless " + ", ".join(rule.unless))
    return "\n".join(out)


def dump(rule_file: RuleFile) -> str:
    body = "\n\n".join(dump_rule(r) for r in rule_file.rules)
    return f"{FENCE}\n{dump_header(rule_file.header)}\n{FENCE}\n\n{body}\n"
