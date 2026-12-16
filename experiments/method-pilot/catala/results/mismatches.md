# Mismatches: Catala arm, slices F1 and F2 (FY 2082/83)

Compared by `tools/run_f1_cases.py` and `tools/run_f2_cases.py` (exact
rational comparison). Slice C is not scored for Catala and was not encoded.

| Slice | Expected entries | Match | Mismatch | Of which unsettled | Unsupported |
|---|---|---|---|---|---|
| F1 | 51 | 51 | 0 | 1 | 0 |
| F2 | 230 | 230 | 0 | 51 | 0 |
| **Total** | **281** | **281** | **0** | **52** | **0** |

**No mismatches.** The details below are not mismatches; they record how the
answers were produced, so the scorer can see what each one depends on.

## How entries that name no reading were answered

- An entry with `"readings": {}` was run under every alternative of each
  pending dispute it leaves open, and the answer is reported only if all runs
  agree (the `note` of each answer lists the runs). They agreed in every case.
  - F2: `F2-first-band-scope` in {all-income, employment-only, literal-cliff}.
  - F1: `F1-round` in {largest-remainder, holder-keeps} and `F1-dcc` in
    {not-recipient, co-recipient}. `F1-round = D-act-silent` is not used to
    produce a number: under it a share that is not a whole number of paisa has
    no single value. Instead every F1 answer is checked against D's admissible
    class (pool conserved, no share negative, each share less than one paisa
    from its exact value), and the note says whether it is inside.
- F1 cases name a provision, not a revenue head. Each was run for every head
  the provision covers (s5.2: the three local taxes; s6.2: VAT and domestic
  excise; s7.2: all five Schedule 4 rows) and the answers agreed.
- The plain `s7.2` cases ask for column totals. They were run with one affected
  province and one affected local level, each taking its whole column.

## Observations for the reviewer (not mismatches)

- Six holder-keeps answers that match the expected values lie **outside**
  reading D's admissible class: F1-s6.2-19 (federation 15 against an exact
  13.3), F1-s7.2-19, F1-s7.2-1000003 (federation 500003 against 500001.5),
  F1-royalty-three-locals-equal, F1-royalty-two-provinces-2-1 and
  F1-royalty-small-pool-three-locals. `interpretation.md` already says
  holder-keeps can fall outside D on three-way splits.
- `F1-vehicle-tax-tanga`: the encoding gives the municipality the whole amount
  through the default rule (the collector keeps it), so no province share is
  computed; the answer reports the province's share as 0.
- The women's rebate flag in the F2 cases was not used as an input. The
  encoding computes eligibility from the facts (woman, individual schedule, no
  other income), and it agreed with the case flag for every `woman-*` case.
- The 60 `expected_not_adopted` entries (F2-surcharge = percentage-points)
  were also run, through the same reading switch, and all 60 match
  (`results/f2-not-adopted.jsonl`).
