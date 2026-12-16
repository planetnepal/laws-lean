# Slice F2 — Income Tax Act 2058, Schedule 1: individual rates, two fiscal years

## Scope

Schedule 1 §1 (natural persons) in two versions:
- **FY 2082/83:** `ne.fy2082-83.jsonl`, IRD consolidation as amended by Finance Act 2082, page
  images `ird-np-amended-fa2082-p157…164`.
  - Pinned: `sch1.1.1` (individual bands, with `.a`–`.e`), `sch1.1.2` (couple bands), the first-band
    proviso `sch1.1.1.a.proviso1` (and `sch1.1.2.a.proviso1`), and the women's rebate `sch1.1.11`.
- **FY 2083/84:** `ne.fy2083-84.jsonl`, Law Commission consolidation, page images
  `lawcommission-np-p149…157`.
  - Pinned: `sch1.1.1` (merged bands) and its proviso; `sch1.1.2`, which is deleted; and
    `sch1.1.11`.

The other `sch1.1.*` clauses are in the packet for context only. Write a single context entry
`context:sch1.1-others` listing which of them modify the pinned computation (e.g. via "subject to
sub-sections (2), (4) and (4a)" or "notwithstanding"), with one line each.

Every garbled clause must be read from the page image.

## Entries

### One entry per pinned clause per year

The `entry` id is `<year>:<clause id>`, e.g. `fy2082-83:sch1.1.1.c`. Keys in `decisions` for
band clauses:
- `lower_paisa`: an integer.
- `upper_paisa`: an integer, or null if open.
- `lower_inclusive`: true or false.
- `upper_inclusive`: true or false.
- `rate`: a rational string such as `"1/10"`.
- `fixed_amount_paisa`: an integer, or null. This is the stated tax on income up to the lower
  edge.
- `fixed_amount_consistent`: true, false or `n/a`. Check the stated fixed amount against the sum
  of the lower bands at their rates, and show the arithmetic in `notes`.
- `income_scope`: e.g. "employment taxable income" against "taxable income". Note when the first
  band says रोजगारीको (from employment).
- `status`: `individual`, `couple` or `both`.

For surcharge clauses, give your preferred reading's parameters, plus:
- `surcharge_kind`: `pct_of_rate` or `percentage_points`;
- `effective_marginal_rate`: a rational string, for each tier.

### One entry `<year>:formula`

The full tax function `tax(income, status)` for that year, written as exact piecewise arithmetic
in paisa under your preferred readings. Include worked values for these incomes (rupees):
- 0;
- 500,000;
- 700,000;
- 1,000,000;
- 2,000,000;
- 5,000,000;
- 6,000,000 for FY 2082/83;
- the equivalent band edges for FY 2083/84.

## Disputes

- `dispute:F2-surcharge` (FY 2082/83): is "थप बीस/तीस प्रतिशत … करको दरमा" 36% and 39% at the
  margin (20% and 30% of the 30% rate), or 50% and 60% (+20 and +30 points)? Also note how the
  FY 2083/84 "विन्दु" (points) wording bears on it.
- `dispute:F2-1pct`: which incomes the first-band proviso exempts from the 1%:
  - sole-proprietorship firm taxpayers;
  - pension income;
  - contributors to the contribution-based social security fund.

  Is the exemption per person or per couple, and does it remove the band or only its 1% rate?
- `dispute:F2-first-band-scope`, if you find one: "रोजगारीको करयोग्य आय" (employment income) in
  band (a). Does non-employment income in the first band face 1%, 0% or something else?
- The women's rebate: "पारिश्रमिक आय मात्र" (remuneration income only), the percentage, and what it
  is a rebate *of* (the tax amount).
