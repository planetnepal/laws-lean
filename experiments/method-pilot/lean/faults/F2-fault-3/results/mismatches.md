# Mismatches — Lean 4 arm, FY 2082/83

Run: `python3 -I gen/run_cases.py ../arms/packet .` (log in `runs/cases-*.log`).
956 expected entries (354 C-matter, 305 C-function, 18 C-law, 51 F1, 230 F2 [counted per entry]).

**Result: 956 match, 0 mismatch, 0 unsupported.** 52 answers are `unsettled` and match an
`unsettled` expectation (51 F2, 1 F1); for F2 the min and max agree exactly.

## Not mismatches, but recorded

- **First run: 28 mismatches, all formatting.** `overlapping_items_that_give_power` is a set; the
  executable printed it in numeric item order (sch6.7 before sch6.19), the packet in string order.
  The printing order was changed; the encoding was not. Every one of the 28 then matched.
- **C-law `other_law` is prose.** `gen/run_cases.py` maps it to (level, ground items, conflicts) by
  keyword; the mapping is in the run log. C-law-11's provincial tariff Act names no item, so it is
  taken to be on the same subject as the municipal law (sch8.19 + sch9.5), not on a chosen item.
- **F1 entries with empty readings** quantify over the two test-case conventions of the pending
  F1-round (largest-remainder and holder-keeps); every such entry gives one answer under both.
  Under D-act-silent (the law) the answer is a set of admissible allocations, not one allocation.
- **F2 entries with empty readings** quantify over the three alternatives of the pending
  F2-first-band-scope; for all-employment incomes they agree.
- **Unsettled F2 answers** come from two open choices the text leaves: the apportionment of the
  band-(a) exemption within a couple with one exempt spouse (range: none exempt to all exempt), and,
  under employment-only, whether bands (b)-(d) carry the stated fixed amount or what clause (a)
  produced (range over the stated amount and both stacking orders of the two incomes).
