# Expected cases and seeded faults

The cases every pilot arm is tested against (protocol section 6). All 139 cases in `cases-review.md`
were approved on 2026-12-16 (`cases:all` in `../reference/signoffs.toml`), after a separate
recalculation that did not see these values agreed on 130 and the other 9 were explained there.
Cases that depend on a reading still with counsel keep every reading until that dispute is signed.

| File | What it holds |
|---|---|
| `cases-review.md` | The cases a person must approve, and the seeded faults |
| `c-matters.jsonl` | Every (matter, level) pair: 118 × 3 |
| `c-functions.jsonl` | Every function in LGOA s11(2), (4) and (5): covered by Schedule 8 or 9, or not |
| `c-laws.jsonl` | 12 test laws: valid, outside power, or in conflict |
| `f1.jsonl` | Revenue sharing and royalties |
| `f2.fy2082-83.jsonl`, `f2.fy2083-84.jsonl` | Income tax, one file per year |
| `f2.random-incomes.txt` | 10,000 incomes with no expected value, for comparing arms |
| `faults.toml` | The seeded faults, the property that should catch each, and the cases it changes |

## Reading a case

- Amounts are whole paisa. A fraction of a paisa is written `"p/q"`.
- `expected` has one entry per reading that changes the answer, with the recommended reading first.
  A dispute that does not affect the case is left out.
- Once a dispute is signed off in `../reference/signoffs.toml`, a rebuild leaves only the adopted
  reading in `expected` and moves the others to `expected_not_adopted`.
- `assumes` lists agreed readings the case relies on. `../reference/signoffs.toml`
  shows which are signed off.
- `unsettled` means the text gives no single answer. An arm passes by reporting that, not by
  choosing a number.
- `lawful_if_act_silent` (F1) lists every allocation allowed if the Act does not fix the rounding.

## How the values were made

`build_cases.py` computes them from the reference interpretation with exact fractions, using none of
the pilot's tools. Each tax is calculated twice, from the fixed amounts and from the marginal rates,
and the two must agree. The figures in the lawyers' briefs .7.9.1 and .7.9.2 are typed in separately
and must come out again. `python3 build_cases.py --check` says whether the files are current.

## Choices made at sign-off

- The protocol asks for hand-computed values. These are scripted, so the approval in
  `cases-review.md` is the hand check.
- The protocol's fault "delete `art58`" also deletes `sch5.35`, which repeats the same rule. Deleting
  `art58` alone changes nothing.
- Three test laws (10, 11 and 12) were added to the protocol's four kinds, one for each open question
  on overlapping lists and on LGOA s11(7).
- Largest remainder rounds at each division the Act makes: a royalty is split among federation,
  province and local first, then each share among its provinces or municipalities.

## Keeping the amendment test fair

Arms get the FY 2082/83 material first. Do not give an arm `f2.fy2083-84.jsonl`, `cases-review.md`
or `build_cases.py` before every arm has frozen: all three contain FY 2083/84 figures.
