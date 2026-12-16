# Rules for Nepal: the facts the Lean backend's data is generated from

`app/rulesolve/lean_gen.py` writes `app/rulesolve/lean/LawsLean/{C,F1,F2}/Data.lean` from these files
(design: `docs/decisions/2026-12-16-lean-backend-design.md`). The logic and the proofs stay
hand-written in Lean.

The Z3 checker for the fiscal slices (`python -m app.rulesolve z3`, `app/rulesolve/z3_check.py`) reads
`f1/` and `f2/` directly. It checks that every input has exactly one answer (totality), answers every
signed fiscal case, and compares its answers with Lean's. It also runs the pilot's fiscal properties and
checks every F1 and F2 Lean theorem against the Z3 queries that state the same thing
(`app/rulesolve/z3_props.py`). `--rules DIR` checks another directory laid
out like this one, for example an edited copy before it replaces these files.

The clingo checker for slice C (`python -m app.rulesolve clingo`, `app/rulesolve/clingo_c.py`) reads
`c/` directly; every fact keeps its rule id. It answers every signed C case, compares the answers and
C1-C4 with Lean, and reports every conflict no priority rule resolves with the rules on both sides.
The priority rules in force (art57.6, art57.7) are `app/rulesolve/asp/priority.lp`.

The seeded-fault suite (`python -m app.rulesolve faults`, `app/rulesolve/faults.py`) plants each fault of
`tests/seeded-faults/np/faults.toml` in a scratch copy of these files and the encodings, and runs every
checker on the copy; the results are in `tests/seeded-faults/np/results.md`.
The gold set (`python -m app.rulesolve gold`, `app/rulesolve/gold.py`) labels every finding the checkers
report on these files from the existing sign-offs and gives each checker's precision:
`tests/gold/np-phase0/precision.md`.

## `c/`: competence (Constitution Schedules 5–9, LGOA s11)

- `c/schedules/`: one file per schedule item, `listed(item(S, N), Level)`. The title carries the working
  English label; the quoted source is the Nepali item text.
- `c/ontology/`: one file per matter-ontology edge, `overlaps|same|broader(item, item, Confidence)`.
- `c/lgoa/`: one file per LGOA s11 heading: its function leaves, the schedule items both readers name,
  and the leaves both readers found uncovered. A `*.c3-breadth.rule` file holds what only one reader
  found (`names_reader_a|b`, `uncovered_reader_a|b`); the Lean model keeps these as the narrow and
  broad readings.

## `f1/`: revenue sharing (IGFA)

One file per provision that divides a pool: `share(Split, Level, Percent)` in the order the Act names
the recipients, and `holder(Split, Level)`, who keeps the remainder under the holder-keeps reading.

## `f2/<fiscal year>/`: Income Tax Act Schedule 1 band tables

One file per clause, in rupees and percent: `band_to` (upper edge), `rate`, `fixed` (the amount stated
at the band's lower edge), `from_band_a`, and for clause (e) `surcharge_above` and `surcharge_rate`
under each reading of F2-surcharge. FY 2083/84 has one table for individuals and couples.

## Status

The first set was converted once from the signed method-pilot reference by
`experiments/method-pilot/reference/to_rules.py`. Points signed off are `formal`; points held for
counsel are `llm-suggested` until signed. From here on these files are the source: edit a fact, run
`python -m app.rulesolve.lean_gen`, and the tests check that `Data.lean` is current.
