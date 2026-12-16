# F2 reading notes: ITA 2058 Schedule 1 §1, FY 2082/83 and FY 2083/84

## How I worked

- **Sources read.** BRIEF, SLICE, protocol §§2–5, and every record in `F2/clauses.jsonl`.
- **Page images.** Every packet clause is `garbled`, so I read all the page images: IRD p.157–164
  and Law Commission p.149–156. The image was the text; `text_normalised` only helped me find my
  place.
- **Context.** The corpus has only Schedule 1, so s.50 (the couple election) was not available. The
  only clause outside the entries that I consulted is `sch1.2.5`.
- **Checks.** Every stated fixed amount matches the sum of the lower bands (F2b). Worked values were
  computed in exact rationals and hand-checked.

## Numerals confirmed from the images

- **FY 2082/83.** The text-layer "दि" is "दश" everywhere: the 10% rate, the 10 lakh edge and the
  10% rebate.
  - Individual table: edges 5/7/10/20/50 lakh; stated amounts Rs 5,000, 25,000 and 85,000.
  - Couple table: edges 6/8/11/20/50 lakh; stated amounts Rs 6,000, 26,000 and 86,000.
- **FY 2083/84.**
  - Edges 10/15/25 lakh, and 40 lakh ("चालिस").
  - Rates 1/10/20/27%, then +2 points ("विन्दु") above 40 lakh.
  - Stated amounts Rs 10,000, 60,000 and 2,60,000.
- **Deletion of §1(2) in FY 2083/84.** It appears only as "(२) ....". I matched its marker to the
  p.151 footnote "deleted by Finance Act 2083"; that match is medium confidence.

## Clauses I could not read with full confidence

- **Proviso to band (a).** Unclear whether it works per person or per couple, whether the two
  funds are joint or alternative, and whether it reaches a sole proprietor's employment income.
- **Band (a), "रोजगारीको".** Does the 1% fall only on employment income? I prefer employment-only,
  with low confidence.
- **FY 2082/83 band (e), 20–50 lakh limb.** Does the surcharge apply only to the excess? That limb
  lacks "बढी भए जति", which the >50 lakh limb has. This is the new `dispute:F2-surcharge-base`.
- **"Couple" in FY 2083/84.** §1(1) no longer refers to the s.50 election.

## What an encoder could easily get wrong

1. **Surcharge.** FY 2082/83 gives 36% and 39% (a percentage of the 30% rate), not 50/60%, and not
   compounded. FY 2083/84 really is points: 27 + 2 = 29%.
2. **FY 2083/84 band (d) is open-ended.** Clause (e) is an *additional* tax on the excess over
   40 lakh.
3. **Edges.** Lower edges are exclusive ("भन्दा बढी"), upper edges inclusive ("सम्म").
4. **The 1% exemption removes the rate, not the band.** The carried amounts in (b)–(d) fall by
   Rs 5,000 / 6,000 / 10,000. Keeping the stated amount for exempt taxpayers creates a cliff and
   breaks F2e.
5. **Couple table.** No 6/8/11 lakh couple edges in FY 2083/84. In FY 2082/83 couples share the
   20 and 50 lakh surcharge thresholds, so their band (d) is narrower.
6. **Women's rebate.** It is tax × 9/10, not an income deduction, and only for remuneration-only
   income. "पारिश्रमिक" (remuneration) is not "रोजगारी" (employment), so use two separate
   predicates.
7. **Rounding.** The Act states none. Keep exact rationals.
8. **Deductions tied to the band-(a) edge move with the year.** §1(9a) (pension) and §1(10)
   (disability) are fractions of that edge. Pension income is also exempt from the 1% under the
   proviso.
9. **Mixed income.** Which income fills the first band first is unspecified, so make it an
   explicit parameter.
