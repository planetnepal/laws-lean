from __future__ import annotations

from conftest import PILOT, make

from app.rulespec.__main__ import main
from app.rulespec.validate import load_corpus


def test_validate_command(capsys, tmp_path):
    assert main(["validate", str(PILOT)]) == 0
    assert "5 file(s) valid" in capsys.readouterr().out
    bad = tmp_path / "bad.rule"
    bad.write_text(make(priority="-3"))
    assert main(["validate", str(bad)]) == 1
    assert "error[priority]" in capsys.readouterr().out


def test_conflicts_command_exits_2_on_unresolved(capsys, tmp_path):
    assert main(["conflicts", str(PILOT)]) == 2
    out = capsys.readouterr().out
    assert "UNRESOLVED" in out and "sch5_5_bank_province" in out
    ok = tmp_path / "ok.rule"
    ok.write_text(make())
    assert main(["conflicts", str(ok)]) == 0


def test_dyadic_command_writes_valid_files(tmp_path):
    out = tmp_path / "dyadic"
    assert main(["dyadic", str(PILOT), str(out)]) == 0
    files, issues = load_corpus(out)
    assert len(files) == 5 and issues == []
    assert {rf.encoding for rf in files} == {"dyadic"}
