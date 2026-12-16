# F1 reading notes: IGFA 2074, ss.5–7 and Schedule 4

## How I worked

- Every F1 clause is garbled. I read all the page images in the packet (pp.3–6 and 20) and
  treated the image as the text. I used `text_normalised` only to find my place.
- The repair errors were cosmetic (e.g. षालीस for चालीस); no figure differed from the images.
- p.6 holds only grant sections. There is no p.21 image, and Schedule 4 with both explanations
  ends on p.20.
- Context: IGFA s2, s3.6, s26 (`text_normalised` only); Constitution art56.4, 59.4, 60, 220.3, 251.1.
- I tested the rounding candidates for monotonicity over pools of 0–2000 paisa with
  `round_check.py`.

## Clauses I could not read with full confidence

- **s6.6 and s6a.6** ("हिसाब मिलान"): I read this as a true-up to exact annual shares. The Act does
  not say so.
- **sch4 Explanation 1:**
  - "affected" and its measure are undefined;
  - the DCC parenthetical leaves unclear whether the DCC takes part of the local 25%.
- **s5.1.a proviso:** nothing shares municipal vehicle tax. My conclusion that the municipality
  keeps it all rests on s26, which I read from garbled text.
- **s5.1:** the non-obstante clause says "यस दफामा" (this section), not "this Act". I read it as
  printed.

## What a formal encoder could easily get wrong

1. **The Act states no rounding rule.**
   - The preferred default, E, floors each transfer out and lets the holder of the money keep the
     remainder. This is a convention, not law.
   - The holder is the municipality in s5.2, the province in s6a, and the Government of Nepal (GoN)
     in s6 and s7.
   - "Remainder to the federation" does not work for s5.2 or s6a, where the federation is not a
     party.
2. **F1b fails under floor-plus-residual rules.**
   - For the three-way splits (70/15/15 and 50/25/25), rules A, C and E are non-monotone for the
     party that takes the residual.
     - Under 70/15/15, D=19 gives the federation 15 and D=20 gives it 14.
     - Under 50/25/25, R=3 gives (3,0,0) and R=4 gives (2,1,1).
   - Largest remainder is monotone in this range, but it needs a tie-break, because 15/15 and 25/25
     always tie.
   - A failure of F1b here comes from the rounding rule, not from the law.
3. **Fund names are reused.**
   - "Federal divisible fund" is used for both the VAT fund (s6.1) and the royalty fund (s7.1).
   - "Province divisible fund" and "local divisible fund" are federal-held in s6.3 but
     province-held in s6a.
   - Give each fund a distinct ID. Never put royalties through 70/15/15.
4. **Each pool has a narrow scope.**
   - s6 covers all VAT but only excise on domestic production.
   - s5.2 covers clauses (b)–(d) only, including the wholly local advertisement tax.
   - s6a covers only province-levied vehicle tax.
   - The Act never says whether pools are gross or net of refunds.
5. **Schedule 4 shares are parameters.** GoN may change them by Gazette notice on the Commission's
   recommendation at the five-yearly review (Explanation 2). F1c holds only for the statutory
   50/25/25. Check that any override sums to one.
6. **Royalty splits are by extent affected, not equal.**
   - Cases with 2 or 3 affected local levels need explicit Commission weights.
   - If no unit is affected, the Act does not say where that column goes. Do not hand it to the
     federation.
7. **Timing differs by section.**

   s5.2 pays the 40% monthly, with no reconciliation clause. s6 and s6a are monthly with year-end
   reconciliation. s7 is annual, with no reconciliation clause.

8. **The split within a level is external.** Splitting a level's share among its units (s6.4,
   s6a.4) follows the Commission's basis and formula. The Act fixes only the level totals.
