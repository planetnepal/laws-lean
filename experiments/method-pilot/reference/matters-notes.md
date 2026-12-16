# Matter ontology draft-1: notes

## Method

- **Sources.** I read `C1/clauses.jsonl` in Nepali, with the English as an aid, and the C2 page images (pp. 11–31). I used `text_normalised` only to find leaves.
- **Nodes and atoms.** There are 118 nodes, one per item; `sch5.1.a` and `sch5.1.b` are folded into `sch5.1`. Items are split on the Nepali enumeration (commas, र, तथा, वा), with each qualifier kept on its matter. That gives 365 atoms. Atom endpoints count from 1 (`atom_index_base: 1`).
- **Edges.** I checked every pair across two exclusive lists, then every exclusive–concurrent pair. I drew an edge only where Nepali words put the same subject in both items:
  - identical words;
  - an unqualified term against a qualified one;
  - policy or standards against operation of the same subject;
  - a general head that contains a specific one.

  Where level qualifiers (केन्द्रीय / प्रदेश / स्थानीय स्तर) seem meant to partition a subject but no criterion is given, the edge is marked `low`, so C2 can run with or without these edges.
- **`property_impact`.** It is `C2` only when the two ends are in different exclusive schedules.

## Counts

- **Edges:** 239 in all (overlaps 170, broader 26, same 43).
- **Exclusive–exclusive (C2):** 95.
  - By pair: sch5–6 35, sch5–8 27, sch6–8 33.
  - By confidence: high 41, medium 31, low 23.
  - By kind: same 13, broader 8.
- **Other edges:** exclusive–concurrent 119, concurrent–concurrent 19, within-schedule 6.
- **Nodes without an edge:** 17.
- **`lgoa_links`:** 40 (covered 30, partly covered 5, not covered 5: `s11.4.l` and `s11.5.a`–`d`).
- **`lgoa_uncovered`:** 43.
  - By level: 6 headings, 37 leaves (28 of them under otherwise-covered headings).
  - By confidence: high 11, medium 26, low 6.

Most uncovered functions fall under another level's matter:
- `s11.2.j.10`, local intellectual property: `sch5.24`;
- `s11.5.c.2`, urban rail: `sch5.20`;
- `s11.5.d.1`, small industries: `sch7.15`;
- `s11.2.j.6`, trading firms: `sch6.11`;
- `s11.2.h.19`, libraries: `sch6.8`.

Four fall under no list at all:
- `s11.4.l`, registration of associations;
- `s11.2.d.4`, tax on herbs, scrap and animals;
- `s11.2.g.6`, building permits;
- `s11.2.u.8`, geological maps.

## Hardest calls

1. **Revenue heads.** 'सेवा शुल्क दस्तुर' and 'दण्ड जरिवाना' appear verbatim in sch5.9, sch6.4, sch8.4 and sch9.6. sch6.4 and sch8.4 also share four more heads: registration fee, vehicle tax, entertainment tax and advertisement tax. I marked these `same`/high. Under reading A they break C2. Whether Art. 60 governs them instead is for the reviewer.
2. **'शान्ति सुरक्षा'.** It is in sch5.4, sch6.1 and sch7.3. Whether 'प्रदेश' in sch6.1 reaches this phrase is unclear.
3. **Unqualified generics against qualified items.** The main cases:
   - 'स्वास्थ्य सेवा' in sch5.16 and sch6.9;
   - 'रेडियो' against FM operation;
   - 'सहकारी संस्था' (sch6.2 = sch8.2) against 'सहकारी नियमन';
   - unqualified 'विश्वविद्यालय मापदण्ड र नियमन';
   - 'व्यापार' and 'यातायात' in sch6.20.
4. **Local-exclusive items that equal concurrent ones.** sch8.20 = sch9.9; sch8.10 = sch7.13; sch8.19 and sch8.9 match sch7.18. The local level is not a party to Schedule 7. These pairs matter for C4.
5. **Exclusive items inside concurrent heads.** sch9.3 contains all of sch5.16; sch9.8 contains sch5.26 and sch6.17; sch7.24 contains sch5.29 land-use policy.
6. **sch5.30 (civil and criminal law).** It overlaps the civil-law items of Schedule 7. I used `overlaps`, not `broader`, because Schedule 7 reads as a carve-out.
7. **s11(5)(a) 'भूमि व्यवस्थापन'.** This is the wording of sch6.16, which is provincial-exclusive.

## sch5.35 and art58

- **art58** gives the federation matters 'उल्लेख नभएको' in any list, **वा** matters 'कुनै तहले प्रयोग गर्ने गरी नतोकिएको' in the Constitution.
- **sch5.35** joins its two limbs with **तथा**. Its second limb is 'यो संविधान र **संघीय कानूनमा** नतोकिएको विषय'. This differs from art58 in three ways:
  1. **Federal law shapes its reach.** A matter that federal law assigns, for example by delegation under LGOA s11(6), leaves the residual.
  2. **'तथा' is ambiguous.** Read as a union it matches art58; read as a conjunction it narrows the second limb.
  3. **Being in an exclusive list matters under reading A.** There sch5.35 also disables provinces and local levels on residual matters, while art58 only confers power. For the four residual-only LGOA functions, reading B gives "local action unauthorised"; reading A gives "local law invalid unless delegated".
- **Edges.** By definition, limb (i) is disjoint from every listed node, so sch5.35 has no edges.
- **C1.** No node depends on art58 alone. Draw the art58-only witnesses from `lgoa_uncovered` entries whose `listed_elsewhere` is empty or `["art58","sch5.35"]`.

## Translation flags noted on nodes

The Law Commission English departs from the Nepali in these places:
- sch5.12 'Inland' for अन्तरदेशीय;
- sch5.23 'astronomy' for अन्तरिक्ष;
- sch6.7 'navigation' for परिवहन;
- sch6.19 drops 'national';
- sch7.15 'mines' for खनिज;
- sch6.2 adds 'banks'.
