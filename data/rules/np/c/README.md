# Slice C rules: competence (Constitution Schedules 5–9, LGOA s11)

The facts the Lean backend's slice C data is generated from (`app/rulesolve/lean_gen.py` writes
`app/rulesolve/lean/LawsLean/C/Data.lean`; design: `docs/decisions/2026-12-16-lean-backend-design.md`).

- `schedules/`: one file per schedule item, `listed(item(S, N), Level)`. The title carries the working
  English label; the quoted source is the Nepali item text.
- `ontology/`: one file per matter-ontology edge, `overlaps|same|broader(item, item, Confidence)`.
- `lgoa/`: one file per LGOA s11 heading: its function leaves, the schedule items both readers name,
  and the leaves both readers found uncovered. A `*.c3-breadth.rule` file holds what only one reader
  found (`names_reader_a|b`, `uncovered_reader_a|b`); the Lean model keeps these as the narrow and
  broad readings.

The first set was converted once from the signed method-pilot reference by
`experiments/method-pilot/reference/to_rules.py`. Points signed off are `formal`; points held for
counsel are `llm-suggested` until signed. From here on these files are the source: edit a fact, run
`python -m app.rulesolve.lean_gen`, and the tests check that `Data.lean` is current.
