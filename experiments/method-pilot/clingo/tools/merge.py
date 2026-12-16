"""Merge per-slice answers into results/answers.jsonl."""
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "results"
lines = []
for s in ("c", "f1", "f2"):
    p = R / f"answers.{s}.jsonl"
    if p.exists(): lines += p.read_text().splitlines()
(R / "answers.jsonl").write_text("\n".join(lines) + "\n")
print(len(lines), "answers")
