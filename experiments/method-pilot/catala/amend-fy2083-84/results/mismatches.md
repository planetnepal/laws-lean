# Mismatches: Catala arm, slice F2, amendment FY 2083/84

Compared by `tools/run_f2_cases.py --year 2083-84` and `--year 2082-83`
(exact rational comparison). Both years run through the same entry scope,
`IncomeTax`, with the fiscal year as an input.

| Year | Expected entries | Match | Mismatch | Of which unsettled | Unsupported |
|---|---|---|---|---|---|
| FY 2083/84 (`answers.jsonl`) | 194 | 194 | 0 | 38 | 0 |
| FY 2082/83 rerun (`answers-fy2082-83.jsonl`) | 230 | 230 | 0 | 51 | 0 |
| FY 2082/83 not adopted (`not-adopted-fy2082-83.jsonl`) | 60 | 60 | 0 | 0 | 0 |

**No mismatches in either year.** The FY 2082/83 outcomes are identical,
entry by entry, to the frozen `../results/f2-answers.jsonl` and
`../results/f2-not-adopted.jsonl`; `results/random-fy2082-83.tsv` is
byte-identical to the frozen `../results/random.tsv`.

## How the answers were produced (not mismatches)

- An entry with `"readings": {}` was run under every alternative of
  `F2-first-band-scope` (the one pending dispute, which names the FY 2083/84
  clause (a) too) and reported only if all runs agree; they agreed in every
  case. The note of each answer lists the runs.
- The FY 2083/84 cases carry no `expected_not_adopted` entries: the surcharge
  disputes concern the FY 2082/83 text only, and the FY 2083/84 scope does not
  read those switches.
- The 38 unsettled FY 2083/84 answers are the couple with one exempt spouse
  (F2-1pct gap, now on the single 10 lakh first band) and, under the pending
  `employment-only` reading, non-employment income above the first band.
- The women's rebate flag in the cases was not used as an input; the encoding
  computes eligibility from the facts and agreed with the flag in every
  `woman-*` case of both years.
