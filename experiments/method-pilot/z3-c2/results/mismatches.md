# Slice C mismatches, z3-c2

Source: `results/compare.json` (written by `src/answer.py`). 675 expected entries across
`c-matters.jsonl` (354), `c-functions.jsonl` (305 entries over 297 functions) and `c-laws.jsonl`
(16 entries over 12 laws). 673 match, 2 do not: both are `unsettled` answers on a function
coverage case. No `unsupported` answers.

## Expected entries

### C-s11.2.h.19 (local libraries and reading rooms), readings `{}`

- Expected: `{"covered": false}`.
- Got: `{"unsettled": "covered depends on C3-breadth: True, False"}`. Under `C3-breadth=narrow` the
  function is covered; under `broad` it is not.
- Diagnosis: the case and `interpretation.md` disagree. The interpretation lists s11.2.h.19 as a
  witness that only reader B gives ("Only B: s11.2.h.19, s11.4.k.3"), and the signed s11.2.h entry
  (reader A's decision) has no uncovered leaf: it covers h.19 through sch9.2 'education'. I encode
  narrow as reader A's witness list and broad as reader B's, as the dispute says, so the answer
  depends on the pending dispute. The case treats h.19 as uncovered under both readings.
- The case has a point. The dispute's own definition of *narrow* says that where another list
  names the matter specifically, that list governs; libraries are named in sch6.8 and sch5.15.
  On that definition h.19 is uncovered under narrow as well. The monotonicity check in
  `properties.toml` ([C3] `observation_monotonicity`) flags exactly these two functions as
  uncovered under broad but covered under narrow, which cannot happen if broad is the wider
  reading. I did not change the encoding to match the case. The reviewer should decide whether
  the narrow witness list should include B's two extra witnesses.

### C-s11.4.k.3 (environment-, disability- and gender-friendly transport), readings `{}`

- Expected: `{"covered": false}`. Got: unsettled (narrow covered, broad uncovered).
- Diagnosis: same as h.19. Reader A's s11.4.k decision lists only k.1 as uncovered; reader B adds
  k.3. The dispute lists k.3 as "Only B". Transport is named in sch6.20, so the narrow definition
  would also make k.3 uncovered.

## Entries for alternatives that were not adopted (`answers_not_adopted.jsonl`, 8 entries, 7 match)

### C-law-10, readings `{"C-excl-excl": "scale-partition"}`

- Expected: `{"unsettled": "depends on where the split between the levels is drawn"}`.
- Got: `{"unsettled": "outcome depends on a reading left open: invalid to the extent of the conflict | valid"}`.
- This is the same class of answer, worded differently. The encoding leaves the scale split as a
  free Boolean, because the ontology curates no split, and reports the range of outcomes.

## Presentation change made during the run (not a mismatch)

In the first full run, 28 `c-matters` answers listed `overlapping_items_that_give_power` in
schedule order (sch6.7 before sch6.19). The case files use plain string order. The sets were
identical in all 28. I switched the output to string order. This changes how the list is
printed, not what the encoding computes.
