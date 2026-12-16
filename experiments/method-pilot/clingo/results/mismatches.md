# Mismatches: clingo arm, FY 2082/83

Comparison of `results/answers.jsonl` (956 entries, one per expected entry) with the packet's
expected cases, by `tools/compare.py` (exact equality after reading `"p/q"` strings and integers as
rationals).

| File | Entries | Match | Mismatch | Of which unsettled (matched) | Unsupported |
|---|---|---|---|---|---|
| c-matters.jsonl | 354 | 354 | 0 | 0 | 0 |
| c-functions.jsonl | 305 | 305 | 0 | 0 | 0 |
| c-laws.jsonl | 16 | 16 | 0 | 0 | 0 |
| f1.jsonl | 51 | 51 | 0 | 1 | 0 |
| f2.fy2082-83.jsonl | 230 | 230 | 0 | 51 | 0 |
| **Total** | **956** | **956** | **0** | **52** | **0** |

No mismatches remain in the frozen encoding. Mismatches seen during development, and what was done:

1. **c-matters, 28 entries: list order only.** `overlapping_items_that_give_power` was sorted in
   natural item order (sch6.7 before sch6.19); the case files use plain string order. Presentation
   only; the driver now sorts as plain strings. No change to the encoding.
2. **f1 `F1-royalty-with-dcc-3-1-1` under F1-dcc = co-recipient: label only.** The DCC's share was
   labelled `dcc`; the case uses `DCC`. Renamed the label in `enc/f1.lp`.
3. **f2, 12 entries at Rs 50,00,000.01 (income 500000001): an encoding bug.** Above Rs 50 lakh I let
   the clause (e) first-tier surcharge slope continue (marginal 45%). Under every reading the first
   tier's slice ends at Rs 50 lakh, so the margin is 30% + 9% = 39%. Fixed in `enc/f2.lp`
   (`sslope`). This was a defect of my encoding, found by the cases, not a case being wrong.

Choices that the cases agreed with but that are mine, recorded so a reviewer can check them:

- **C3-breadth = narrow.** I take the narrow witnesses as reader A's 29 plus reader B's 2 (s11.2.h.19,
  s11.4.k.3): a narrow reading cannot cover a function that the broad reading leaves uncovered.
  Heading items: narrow = the adopted items; broad = adopted plus reader B's extra items.
- **C2-dup = by-constitutional-matter.** The Schedule 8 item counts as the specific (narrower) one
  only where the ontology has a `broader` edge from the Schedule 9 atom to it; `same` and `overlaps`
  edges make the matter concurrent. A law is treated as resting on a duplicated function only where
  it regulates both listings (C-law-11), not wherever any edge links a Schedule 8 and 9 item.
- **F2-first-band-scope = employment-only.** Clauses (b)-(d) state a figure (Rs 5,000) and say it is
  'as per clause (a)'. Where clause (a) produced less (non-employment income in the first slice) the
  two diverge; the encoding keeps both and reports the range as unsettled.
- **Mixed income (woman-mixed).** Other income is stacked at the bottom of the income, as the case
  convention says (the first Rs 1 lakh is other income).
- **{} entries.** Each reading-independent entry was also run under every alternative of every
  pending dispute in its slice; none differed.
