"""Two encodings of one source: standard deontic and dyadic.

The deontic encoding writes a conditional norm as `if c then O(a, b)`; the dyadic one writes
it as `O(a, b | c)`. `to_dyadic` derives the dyadic file from the deontic one, so both come
from the same source text. Encoders may then edit either side (a dyadic reading can differ
on contrary-to-duty or exception structure); `compare_encodings` reports every place where
the two no longer say the same thing. A divergence is a finding about ambiguity in the
source, so it is returned, never suppressed.

The comparison is syntactic: rules are matched by label and compared modulo the order of
conditions. Variable renaming is not normalised, so `X` versus `Y` counts as a divergence.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, replace

from .model import Norm, Rule, RuleFile


def to_dyadic(rf: RuleFile) -> RuleFile:
    if rf.encoding != "deontic":
        raise ValueError(f"to_dyadic needs a deontic file, {rf.where()} is {rf.encoding!r}")
    header = copy.deepcopy(rf.header)
    header["encoding"] = "dyadic"
    header["derived_from"] = f"{rf.id}@deontic"
    rules = []
    for rule in rf.rules:
        if isinstance(rule.head, Norm) and rule.conditions:
            head = replace(rule.head, given=rule.conditions + rule.head.given)
            rule = replace(rule, head=head, conditions=())
        rules.append(rule)
    return RuleFile(header=header, rules=rules, path=None)


def normal_form(rf: RuleFile, rule: Rule) -> tuple:
    """An encoding-independent reading of one rule."""
    conditions = frozenset(str(a) for a in rule.all_conditions())
    if isinstance(rule.head, Norm):
        head = (rule.head.modality, str(rule.head.agent), str(rule.head.action))
    else:
        head = ("fact", str(rule.head))
    return (head, conditions, frozenset(rule.unless), rf.effective_priority(rule))


def describe(form: tuple) -> str:
    head, conditions, unless, priority = form
    text = f"{head[0]}({', '.join(head[1:])})" if head[0] != "fact" else head[1]
    if conditions:
        text += " given " + ", ".join(sorted(conditions))
    if unless:
        text += " unless " + ", ".join(sorted(unless))
    return f"{text} [priority {priority}]"


@dataclass(frozen=True)
class Divergence:
    id: str
    label: str | None
    kind: str  # "missing-encoding" | "missing-rule" | "rule-differs"
    deontic: str | None
    dyadic: str | None

    def __str__(self) -> str:
        where = f"{self.id}#{self.label}" if self.label else self.id
        return f"{where}: {self.kind}: deontic={self.deontic!r} dyadic={self.dyadic!r}"


def compare_encodings(files: list[RuleFile]) -> list[Divergence]:
    by_id: dict[str, dict[str, RuleFile]] = {}
    for rf in files:
        by_id.setdefault(rf.id, {})[rf.encoding] = rf
    out: list[Divergence] = []
    for pid in sorted(by_id):
        pair = by_id[pid]
        deo, dya = pair.get("deontic"), pair.get("dyadic")
        if deo is None or dya is None:
            have = "deontic" if deo else "dyadic"
            out.append(Divergence(pid, None, "missing-encoding", have if deo else None, have if dya else None))
            continue
        left = {r.label: normal_form(deo, r) for r in deo.rules}
        right = {r.label: normal_form(dya, r) for r in dya.rules}
        for label in sorted(set(left) | set(right)):
            a, b = left.get(label), right.get(label)
            if a is None or b is None:
                out.append(Divergence(pid, label, "missing-rule", a and describe(a), b and describe(b)))
            elif a != b:
                out.append(Divergence(pid, label, "rule-differs", describe(a), describe(b)))
    return out
