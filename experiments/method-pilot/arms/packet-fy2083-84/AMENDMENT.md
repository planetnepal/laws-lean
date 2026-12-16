# Amendment brief: FY 2083/84

Finance Act 2083 amended Schedule 1 of the Income Tax Act. Your arm has frozen its FY 2082/83
encoding. This brief releases the FY 2083/84 material and measures what the amendment costs your
arm (protocol sections 7 and 8, "Amendment"). Read `protocol.md` section 8 and the F2 parts of
`interpretation.md`: the `fy2083-84:` entries and the disputes that name FY 2083/84.

The rules of the first brief (`../packet/BRIEF.md`) still apply: read only the two packets and your
own arm folder, write only in your arm folder, do not tune to cases, do not commit, push or install,
no attribution lines. **Time budget: 3 hours of wall-clock time** from your first `AMENDMENT` entry in
`EFFORT.md`.

## What is in this packet

| File | What it is |
|---|---|
| `interpretation.md` | The full reference interpretation, both years. |
| `protocol.md` | The full protocol. |
| `clauses/F2-ita-sch1.fy2083-84.ne.jsonl` | The amended Schedule 1 §1 (Nepali). |
| `cases/f2.fy2083-84.jsonl` | The signed FY 2083/84 cases, in the same format as before. |

The random incomes are the same file as before: `../packet/cases/f2.random-incomes.txt`.

## What to do

1. **Start.** Add an `AMENDMENT` section to `EFFORT.md` with a UTC timestamp. Copy your frozen
   encoding (sources and build files, not results, witnesses, fault copies or build caches) to
   `amend-fy2083-84/` in your arm folder, and work only there. The frozen encoding stays untouched.
2. **Amend.** Make the copy handle **both** years, as a maintained codebase would: FY 2082/83 must
   still give the same answers. Encode the FY 2083/84 provisions from `interpretation.md`, with the
   pending disputes as switchable readings, as before.
3. **Answer** every FY 2083/84 case into `amend-fy2083-84/results/answers.jsonl` (same format as
   before), and rerun the FY 2082/83 cases into `amend-fy2083-84/results/answers-fy2082-83.jsonl`;
   they must still match. List mismatches in `amend-fy2083-84/results/mismatches.md`.
4. **Random incomes:** `amend-fy2083-84/results/random.tsv`, same rules as before, for FY 2083/84.
5. **Properties.** Rerun every F2 property for FY 2083/84 (F2a to F2f), and now also **F2g**: the
   difference FY 2083/84 minus FY 2082/83, as a function of income and status. Report where it is
   positive, zero and negative (income ranges per status, under the adopted readings), and prove or
   check what your tool can, e.g. "no status pays more in FY 2083/84 at any income", or a witness
   where someone does. Results to `amend-fy2083-84/results/properties.toml`, same classes as before.
   For Lean: report how many FY 2082/83 theorems broke, how many you repaired and how, and the new
   manual proofs with their length.
6. **Measure** and write to `amend-fy2083-84/results/amendment.toml`:
   - `hours`: wall-clock from your AMENDMENT start to the end;
   - `lines_added`, `lines_removed`, `files_changed`: from `diff -ru` between the frozen sources
     and the amended copy, counting code only (not quoted law, not generated files); say how you
     counted;
   - for Lean: `proofs_broken`, `proofs_repaired`, `manual_proofs_new` (with lines);
   - what had to change that a lawyer would not expect from the text of the amendment.
7. **Freeze** `amend-fy2083-84/` with `FROZEN` (time and sha256 of every file), as before.

## When you finish

Reply with: hours; lines added/removed and files changed; FY 2083/84 case counts (match, mismatch,
unsettled, unsupported); whether FY 2082/83 still all match; the F2 property results for FY 2083/84;
the F2g result; for Lean the proofs broken and repaired; and what was hardest about the amendment
in this tool. State results, not plans.
