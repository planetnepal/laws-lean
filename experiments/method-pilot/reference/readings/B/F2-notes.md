# F2 reading notes: ITA 2058 Schedule 1 §1, FY 2082/83 and FY 2083/84

## How I worked

- **Sources read.** Protocol §§2-5, the slice brief and every record in `clauses.jsonl`.
  `context_ids` is empty throughout.
- **Page images.** Every pinned clause is garbled, so each was read from its page image:
  - IRD consolidation: p.157 (individual bands and proviso), p.158 (couple bands and proviso),
    p.161 (women's rebate);
  - Law Commission consolidation: p.150 (merged bands, proviso, deleted (2)) and p.153 (rebate).
- **Context pages.** IRD p.159-162 and p.164; Law Commission p.149 and p.151-155.
- **Checks.** All seven fixed amounts match the lower bands (worked values recomputed exactly):
  - FY 2082/83 individual: Rs 5,000, 25,000 and 85,000;
  - FY 2082/83 couple: Rs 6,000, 26,000 and 86,000;
  - FY 2083/84: Rs 10,000, 60,000 and 260,000.

## Text-layer corruptions (settled by the images)

- "दश" (ten) shows as "दि" in the FY 2082/83 text layer: the 10% rate in (b), the Rs 1,000,000
  edge in (c)/(d), and the 10% rebate.
- The proviso's `text_normalised` "कोषर" hides "कोष र": contributors to the Pension Fund and/or
  the contribution-based SSF.
- FY 2083/84 (d) is open-ended at 27% ("सत्ताईस"); (e) adds "दुई प्रतिशत विन्दु" above
  Rs 4,000,000.

## Clauses I could not read with full confidence

- **First-band scope ("रोजगारीको").** Confidence is low. I prefer 1% on all first-slice income,
  because the proviso exempts sole proprietors, whose income is business income.
- **Couple treatment of the 1% proviso and the women's rebate.** Confidence is low. Both speak
  of a natural person, and the text gives no rule for a mixed couple.
- **FY 2082/83 (e).** See `dispute:F2-surcharge-base` (new). The text never extends the 30% above
  Rs 2,000,000. Tier 1 lacks "बढी भए जति" (on the excess). Literally, the tiers are exclusive.
  Only the cumulative reading is continuous.
- **Context clauses (13) and (17).** Figures not checked against the images; outside the pinned
  computation.

## Easy mistakes for an encoder

1. **Inclusive and exclusive edges.** "सम्म" means up to and including, and "भन्दा बढी" means
   strictly above. In paisa, 5 lakh = 50,000,000.
2. **The proviso removes the 1% rate, not the band.** For an exempt taxpayer the "Rs 5,000 under
   (a)" in (b)-(d) becomes 0 at every income level. Otherwise there is a Rs 5,000 cliff, and
   F2e fails.
3. **The surcharge is a percent of the 30% rate in FY 2082/83, but points in FY 2083/84.**
   - FY 2082/83: marginal rates of 36% and 39%. The extra over 30% is 3/50 on Rs 2-5 million and
     9/100 above Rs 5 million.
   - FY 2083/84: 27% + 2 = 29%, not 27% × 1.02.
4. **The FY 2082/83 couple schedule keeps the individual surcharge thresholds** (Rs 2 million and
   Rs 5 million). Only bands (a)-(d) are shifted.
5. **FY 2083/84 has one schedule for both statuses.** `sch1.1.2` is deleted, so a couple's joint
   income gets a single Rs 1,000,000 first band (relevant to F2g).
6. **The women's rebate is a rebate of tax, applied last.** It is 1/10 of the computed tax, not a
   deduction from income. "पारिश्रमिक" (remuneration) is not the same word as "रोजगारी"
   (employment).
7. **No rounding rule exists anywhere in §1.** 1% of a paisa amount and 10% of a tax can be
   fractional. Keep exact rationals, or report any rounding as an assumption.
8. **Some deductions are tied to the band.** §1(9a) (25%) and §1(10) (50%) are fractions of the
   (a) amount, so they double in FY 2083/84. §1(16a) and the new §1(16b) also change taxable
   income before the bands.
9. **Capital gains.** In FY 2083/84 the §1(3)/(4) threshold is Rs 1,000,000 for both statuses.
