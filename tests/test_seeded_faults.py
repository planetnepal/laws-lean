"""The seeded-fault suite (app/rulesolve/faults.py, tests/seeded-faults/np/faults.toml): every fault
applies to the current repo, the unedited inputs come out clean, and planted faults are caught.
The full run (every fault through Lean, Z3 and clingo) is `python -m app.rulesolve faults`; its
results are in tests/seeded-faults/np/results.md."""

from pathlib import Path

import pytest

from app.rulesolve import faults

ROOT = Path(__file__).resolve().parents[1]
FAULTS = faults.load()


def test_every_fault_is_well_formed():
    assert len(FAULTS) >= 19
    for f in FAULTS:
        assert f["slice"] in {"C", "F1", "F2"} and f["class"] and f["what"] and f["planted"] and f["edit"], f["id"]
    assert sum(1 for f in FAULTS if f.get("pilot")) == 11
    assert {"contradiction", "removed exception", "swapped priority", "circular reference"} <= {f["class"] for f in FAULTS}


@pytest.mark.parametrize("fault", FAULTS, ids=[f["id"] for f in FAULTS])
def test_every_edit_applies_to_the_current_repo(fault):
    seen: dict[str, str] = {}
    for e in fault["edit"]:
        p = ROOT / e["path"]
        if e.get("delete"):
            assert p.exists(), e["path"]
        elif "text" in e:
            assert not p.exists(), e["path"]
        else:
            text = seen.get(e["path"]) or p.read_text(encoding="utf-8")
            assert text.count(e["find"]) == 1, (e["path"], e["find"])
            seen[e["path"]] = text.replace(e["find"], e["replace"])


def test_an_edit_that_does_not_apply_is_refused(tmp_path):
    (tmp_path / "x.rule").write_text("a\na\n", encoding="utf-8")
    with pytest.raises(ValueError, match="occurs 2 times"):
        faults.apply({"id": "t", "edit": [{"path": "x.rule", "find": "a", "replace": "b"}]}, tmp_path)


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    return tmp_path_factory.mktemp("faults")


def test_baseline_is_clean_and_seeded_faults_are_caught(base):
    checkers = ["validator", "z3", "clingo"]
    clean = faults.run_one(None, base, checkers, 600, False)
    assert "error" not in clean and all(not r["detections"] for r in clean["results"].values())
    by_id = {f["id"]: f for f in FAULTS}
    c = faults.run_one(by_id["removed-art57-7"], base, checkers, 600, False)
    assert {d["check"] for d in c["results"]["clingo"]["detections"]} >= {"conflict", "case", "property"}
    assert "z3" not in c["results"]                                   # not a fiscal fault
    f = faults.run_one(by_id["F2-fault-2"], base, checkers, 600, False)
    props = {d.get("property") for d in f["results"]["z3"]["detections"] if d["check"] == "property"}
    assert {"F2b", "F2d"} <= props
