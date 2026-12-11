from __future__ import annotations

import copy
from pathlib import Path

import pytest

from app.rulespec import parse_text

REPO = Path(__file__).resolve().parents[2]
PILOT = REPO / "tests" / "seeded-faults" / "np-art57-sch5"

VALID = """\
+++
schema = "laws-lean/rule@0"
id = "np.test.art1.1"
encoding = "deontic"
status = "draft"
priority = 50

[source]
corpus = "np"
document = "test"
version = "2026-01-01"
clause = "art1.1"
span = [10, 25]
text = "Office holders "

[provenance]
author = "human"
+++

rule t_office
  if holds_office(A, O)
  then O(A, report(O))
"""


@pytest.fixture
def valid_text() -> str:
    return VALID


@pytest.fixture
def valid_rf():
    return copy.deepcopy(parse_text(VALID, "valid.rule"))


def make(header_extra: str = "", body: str = "rule r\n  then f(a)\n", encoding: str = "deontic", **fields) -> str:
    """Build a .rule text with a valid source block; `fields` override top-level keys."""
    top = {"schema": '"laws-lean/rule@0"', "id": '"np.test.x.1"', "encoding": f'"{encoding}"', "status": '"draft"', "priority": "10"}
    top.update({k: v for k, v in fields.items()})
    lines = [f"{k} = {v}" for k, v in top.items() if v is not None]
    return (
        "+++\n"
        + "\n".join(lines)
        + "\n"
        + header_extra
        + '\n[source]\ncorpus = "np"\ndocument = "test"\nversion = "2026-01-01"\nclause = "x.1"\nspan = [0, 4]\ntext = "abcd"\n'
        + "+++\n"
        + body
    )
