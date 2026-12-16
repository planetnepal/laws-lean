# F1 reading notes: IGFA 2074, ss.5-7 and Schedule 4

## How I worked

- I read BRIEF.md, SLICE.md and protocol.md sections 2-5.
- I dumped all 36 records in `clauses.jsonl`. Every one is garbled.
- I read the page images for pp. 3, 4, 5 and 20 and treated them as the text. `text_normalised`
  served only as a locator. It misrenders चालीस as "षालीस", पन्ध्र as "पन्र" and सञ्चित as
  "सञ्षित". The numbers I relied on (60/40, 70/15/15, 50/25/25 in all five rows) are confirmed
  from the images.
- p.6 holds only grants (ss.10-11) and is out of scope.
- The slice mentions p.21, but no p.21 image is in the packet. Schedule 4 ends on p.20, with both
  explanations, so I do not think anything is missing.
- For context only, I consulted:
  - IGFA s2 (definitions), s3(6) (GoN levies royalties) and s26 (income goes to one's own
    consolidated fund);
  - Constitution art. 60 and art. 251(1).
- I wrote one entry per substantive clause ID, folding the empty section headings (s5, s6, s6a,
  s7) into their first child.
- There are four dispute entries:
  - F1-round (required);
  - F1-affected (required);
  - two new ones: F1-dcc and F1-proviso-vehicle.
- For F1-round I ran a small check (`rounding_check.py`, in this folder) of four rounding rules.
  The ratios have denominators dividing 20, so the results repeat every 20 paisa, and a run over
  0-20,000 paisa is exhaustive.

## Clauses I could not read with full confidence

- **sch4.explanation1.** "Affected" is undefined. The parenthesis naming the District
  Coordination Committee is ambiguous (dispute:F1-dcc, low confidence).
- **sch4.explanation2.** It is unclear whether changes are allowed only at the five-yearly review.
  Whether any Gazette notice has changed the 50/25/25 rows is outside the packet.
- **s6.6 and s6a.6.** The method of the year-end "हिसाब मिलान" (reconciliation) is not stated.
- **s5.1.a proviso.** The local-collected vehicle tax is left unshared only by silence.

## Easy mistakes for a formal encoder

1. **Rounding is not law.** No clause states a rounding rule. Rules that hand the residual to the
   federation or collector (truncate-to-federation, or half-even with residual) break
   monotonicity (F1b) and the 1-paisa quota bound for 70/15/15 and 50/25/25:
   - truncate: at 70/15/15, pool 6 gives (6,0,0) and pool 7 gives (5,1,1);
   - half-even: pool 3 gives (3,0,0) and pool 4 gives (2,1,1).

   Largest remainder passes both, but needs an extra-legal tie-break, because the province and
   local shares tie whenever their ratios are equal. A failure of F1b under a chosen convention is
   not a defect in the law.
2. **Tier versus unit.** The 15% / 40% / 25% figures are tier totals. The split among units comes
   from Commission weights (s6.4, s6a.4) or "degree affected" (sch4 expl. 1). Both are external
   data and cannot be derived from the Act.
3. **Direction of s5.2.**
   - The local level collects. It keeps 60% in its own consolidated fund and sends 40% to the
     provincial consolidated fund, monthly. There is no divisible fund and no pooling.
   - The pool covers only (kha) registration fee, (ga) entertainment tax and (gha) advertisement
     tax. Advertisement tax is in the pool although the province has no levying role.
   - Vehicle tax is not in the pool.
4. **Direction of s6A.** The province collects and splits 60% province, 40% locals, the reverse of
   s5.2. The pool is per province, and the locals are those in that province (implied).
5. **Name collisions.**
   - "प्रदेश विभाज्य कोष" and "स्थानीय विभाज्य कोष" each name a GoN-held fund (s6.3) and a
     province-held fund (s6a.1, s6a.3).
   - "एक सङ्घीय विभाज्य कोष" appears in both s6.1 and s7.1.

   Use distinct identifiers and keep the pools separate.
6. **Timing differs.**
   - s5.2: monthly, attached to the 40%. No reconciliation clause.
   - s6 and s6A: monthly, with reconciliation in the last fiscal month.
   - s7: annual, with no reconciliation clause.

   Rounding per month and per year can give different totals.
7. **Royalty ratios are defaults.** The government may change them by Gazette notice (expl. 2).
   Version them, and state the as-of date (consolidation amended up to 2075-11-19 BS) when
   claiming F1c.
8. **Royalty recipients are only the concerned or affected units**, not all provinces or local
   levels. The Act gives no rule for a tier with no affected unit.
9. **The VAT pool is all VAT.** Only the excise duty is limited to domestic production (preferred
   reading). Excise on imports is not in the pool.
10. **The proviso classes** (tanga, rickshaw, auto-rickshaw, e-rickshaw) are outside the s6A
    pool. On the preferred reading the collecting local level keeps 100%.
