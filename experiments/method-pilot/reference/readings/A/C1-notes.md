# Slice C1 reading memo (Arts. 57–58, Schedules 5–9)

## How I worked
- Read the brief, the slice, protocol §§2–5 and every record in `C1/clauses.jsonl`. All records are clean DOCX text, so no page images were needed.
- For context I read only Constitution clauses, each cited in `context_ids`: Arts. 1(1), 56, 59(2), 60(1) proviso, 109, 133(1), 162(4), 197, 214(2), 217(1), 221(2), 226, 231(3), 232, 274(4), 296(4) and 306(1).
- Items are split on Nepali punctuation and conjunctions, with qualifiers distributed. `sch5.1.a` and `sch5.1.b` are folded into `sch5.1`.
- 135 entries: 8 articles, 5 headers, 118 items, and 4 disputes (C-excl, residual, and two new ones: `multi-list-overlap` and `exclusive-vs-concurrent-same-matter`).

## Positions
- **C-excl: A.** The disability comes from lack of competence, not from listing:
  - Arts. 109, 197 and 221(2) confine each legislature to its named schedules.
  - A law outside them is void to the extent of the inconsistency (Art. 1(1)).
  - Arts. 231(3), 232(7) and 296(4) confirm the federation is normally excluded from Schedule 6.
  - 57(6) and 57(7) cover only laws made under 57(3) and 57(5), that is Schedules 7 and 9. They never reach exclusive lists.
- **Residual: same default.** Art. 58 uses "or". `sch5.35` uses "and" and adds "federal law". Neither reaches a listed matter.

## Uncertain readings
- **Ambiguous splits.** `n_matters` is a judgement for 5.1, 5.3, 5.10, 5.18, 5.20, 6.1, 6.4 ("tourism" or "tax on tourism"?), 6.7, 6.8, 6.19, 7.1, 7.3, 7.5, 7.11, 7.23, 8.9 and 9.11.
- **Spelling.** 57(6) and 57(7) print "आमान्य" for "अमान्य". I read it as a variant spelling.

## English that changes meaning
- 5.12: "अन्तरदेशीय" (cross-border) is given as "Inland".
- 5.23: outer space is given as "astronomy".
- 5.11: "standards" is dropped.
- 6.7: transport is given as "navigation".
- 6.19: "national" is dropped.
- 7.15: minerals is given as "mines".
- 7.23: "utilisation" is applied to every head.
- 6.2: "banks" is added.

## Traps for encoders
1. **Same words in two exclusive lists.** C2 fails on the literal text. No conflict rule exists, so C4 must report "no rule":
   - health services (5.16, 6.9);
   - peace and security (5.4, 6.1);
   - service charge/fee and penalty (5.9, 6.4, 8.4);
   - registration fee, vehicle, entertainment and advertisement tax (6.4, 8.4);
   - cooperative institutions (6.2, 8.2);
   - FM (6.3, 8.3);
   - tourism fee (5.9, 8.4).
2. **Exclusive and concurrent at once:**
   - 5.32 and 9.10;
   - 8.20 and 9.9;
   - 8.10 and 7.13;
   - civil law 5.30 against 7.1, 7.5 and 7.7;
   - land use policy 5.29 against land policy 7.24.
3. **Policy/implementation pairs.** Use `overlaps` edges; do not merge:
   - water (5.11, 6.19, 7.23, 9.7);
   - forest (5.27, 6.19);
   - health (5.16, 6.9, 8.9, 9.3);
   - education (5.15, 6.8, 8.8, 9.2);
   - mines (5.26, 6.17, 7.15, 8.21, 9.8);
   - statistics (5.13, 6.6, 8.6, 8.17, 9.11);
   - cooperatives (six places).
4. **Duplicates inside one schedule:** royalty (9.6, 9.14) and cooperatives (8.2, 8.15).
5. **Open-ended heads:** 9.5 ("services such as"), 6.14, 7.12, 5.10 and 6.5.
6. **"सेवा शुल्क दस्तुर":** one matter in Schedules 5, 6 and 8, but two in 9.6, where there is a comma.
7. **Local law:** only rural municipal and municipal assemblies make it, not the District Assembly. Art. 226(2) makes its procedure a matter of provincial law.
8. **Federal power over Schedule 6 is conditional:** 231(3) needs a request from two or more provinces; 232(7) applies during Federal Rule; 296(4) is transitional.
9. **Voidness is partial:** void to the extent of the conflict, judged per provision.
