# Mismatches: clingo arm, amendment test (FY 2083/84)

Comparison by `tools/compare.py` (exact equality after reading `"p/q"` strings and integers as
rationals) of `results/answers.jsonl` (FY 2083/84) and `results/answers-fy2082-83.jsonl` (FY 2082/83
rerun with the amended encoding) against the packets' expected entries.

| File | Entries | Match | Mismatch | Of which unsettled (matched) | Unsupported |
|---|---|---|---|---|---|
| f2.fy2083-84.jsonl | 194 | 194 | 0 | 38 | 0 |
| f2.fy2082-83.jsonl (rerun) | 230 | 230 | 0 | 51 | 0 |

No mismatches. Both were right on the first run of the amended encoding; nothing was fixed against
the cases.

The FY 2082/83 rerun is byte-identical to the frozen `../results/answers.f2.jsonl` (`cmp`).

Choices carried over from FY 2082/83 that the FY 2083/84 cases agreed with:

- **F2-first-band-scope = employment-only:** clauses (b)-(d) state a figure (now Rs 10,000) and say
  'as per clause (a)'. Where clause (a) produced less, the encoding keeps both and reports the range
  as unsettled, the same as before.
- **couple-one-exempt:** the apportionment of the proviso within a couple is a gap in the text
  (F2-1pct). Both options are kept and the answer is the range. In FY 2083/84 the couple first band is
  Rs 10 lakh, the same as the individual band.
- **{} entries:** each reading-independent entry was also run under every alternative of the pending
  F2-first-band-scope dispute. Notes record where the outcome differs.
