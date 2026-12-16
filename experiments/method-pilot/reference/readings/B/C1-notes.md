# Slice C1 reading memo

## How I worked

I read all 134 packet clauses in Nepali first, then compared each with `en_lawcommission`. All are clean DOCX text, so I needed no page images. For context I read Articles 1(1), 56, 59, 60, 109, 133(1), 137(2), 162(4), 197, 214, 221, 226, 231, 232, 274(4), 296(4) and 306(1).

I split items on the Nepali enumeration (commas, र, तथा, वा) and kept each qualifier with its noun. A parenthetical list ending in "समेत" (including) stays one matter. A defining parenthetical is split, keeping the head as a prefix (sch7.5, sch8.4).

There are 135 entries:
- 8 for Articles 57 and 58;
- 5 schedule headers;
- 118 items;
- 4 disputes.

## Positions

- **C-excl = A in outcome.** Article 57(1)–(5) only grants. The disability comes from the closed grants:
  - art109 for the Federation (Schedules 5, 7 and 9, plus art58);
  - art197 for the provinces (Schedules 6, 7 and 9);
  - art221(2) and art226(1) for local assemblies (Schedules 8 and 9).

  Article 1(1) makes a law void to the extent of inconsistency, so even an ultra vires law is void only in part. Articles 57(6) and 57(7) reach only clauses (3) and (5), so they do not apply to exclusive lists.
- **Residual.** art58 and sch5.35 are one rule in effect, but their limb (b) wording differs. sch5.35 places the residue inside Schedule 5, so art109 covers it.
- **New disputes:**
  - a matter in two exclusive lists (`gap`);
  - a matter in both an exclusive and a concurrent list (`concurrent-controls`).

## Less certain

- **Splits and qualifier scope:** sch5.1, 5.3, 5.10/6.5, 5.13, 5.18, 6.1, 6.4 ("पर्यटन"), 6.7, 6.8, 7.1, 7.3, 7.5, 7.23, 8.4 and 9.5 ("जस्ता" makes it open).
- **art58 limb (b).**
- **Source oddities:**
  - sch5.7 and sch6.20 end with a comma;
  - 57(6) and 57(7) spell the void word "आमान्य".

## Where the English changes the meaning

- sch5.12: "Inland" for अन्तरदेशीय, which means cross-border.
- sch5.23: "astronomy" for outer space.
- sch5.11: "standards" is dropped.
- sch6.2: "banks" is added.
- sch6.7: "navigation" for transport.
- sch6.19: "national forests" becomes "use of forests".
- sch7.23: "utilization" is spread over every item.

## Easy mistakes for encoders

1. **Encoding disability as "listed in another level's exclusive list".** It should be ¬power(level, m) over every list granted to that level. Matters in two exclusive lists are real C2 witnesses unless the ontology separates them:
   - health services (5.16/6.9);
   - cooperatives (6.2/8.2);
   - FM (6.3/8.3);
   - six revenue heads (6.4/8.4);
   - language and culture (6.18/8.22).
2. **Applying 57(6)/(7) to exclusive lists.** Report unresolved priority.
3. **Local levels and Schedule 7.** Local levels have no Schedule 7 power. The local part of 57(6) works only through clause (5).
4. **Schedule 9 priority.** The order is federal > provincial > local. The prevailing law must itself be valid, and a later federal law also prevails.
5. **Partial voidness.** Voidness is partial, not whole-law. This holds for the conflict rules and for ultra vires laws.
6. **sch5.35 as an ordinary matter node.** Treating it that way would make everything "listed". Encode it once.
7. **Duplicates within one list.** Merge these as `same`:
   - sch9.6/9.14 (royalty);
   - sch7.11/7.25 (employment);
   - sch8.2/8.15 (cooperatives);
   - sch5.1/5.2 (defence).
8. **String matching instead of curated edges.** These need curated edges:
   - sch5.30 (making civil and criminal law) against the Schedule 7 civil-law subjects;
   - sch5.17 against sch8.12;
   - "peace and security" in 5.4, 6.1 and 7.3.
9. **sch6.2 "with the consent of the centre".** This is a condition on exercise, not a matter.
