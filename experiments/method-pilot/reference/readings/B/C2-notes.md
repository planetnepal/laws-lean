# C2 reading notes: LGOA 2074 s11

## How I worked

- Read all 22 page images (pp.11–32) as the text. `text_normalised` served only to find my place.
- Mapped each heading against Schedules 8 and 9 in the Constitution `ne.jsonl` (clean DOCX), with
  English as an aid. Also read Schedules 5–7 and Articles 57–59, 214, 221, 226 and 232 to judge
  overlaps.
- `context_ids` use bare Constitution IDs (`sch8.4`).
- Conventions:
  - `n_leaves` counts numbered items printed under a heading. `s11.2.a` = 2, because its 12 lettered
    sub-items sit under item (2). `s11.4.h` = 0, because the heading is itself the function.
  - `schedule_items` lists the items the heading or any of its leaves falls under.
- Every packet clause ID appears in some entry.

## Amendments seen

- **2075:**
  - wording changes in s11.2.d.6 (a word deleted), d.7, u.7, s11.4.b.2, e.21 and s11.7;
  - headings s11.4.l and s11.5.d inserted.
- **2081:** item (11क) inserted under s11.2.t (ambulances and fire engines).

## Clauses I could not read with full confidence

All images were legible. The doubts are about meaning:

- **s11.2.c.2**: does the 100 W cap extend to it?
- **s11.4.b.5**: literally says "minimum price" of medicines.
- **s11.4.d.3**: royalty only, or extraction too?
- **Coverage judgements**: g.6, g.10, h.19, j.10, k.4, n.1, n.3, q.6–q.8, s11.4.k.1 and k.3 are
  marked `medium`, with alternatives.

## Encoder pitfalls

1. **(11क) has no clause ID.** It is merged into `s11.2.t.11`, and the printed list has 13 items.
2. **Garbling.**
   - text_normalised gives "दि" for "दक्ष" (q.3) and garbles "पत्रपत्रिका", "भूमिगत" and
     "इजाजतपत्र".
   - The exact limits are FM ≤ 100 W and hydropower ≤ 1 MW, both inclusive. The 1 MW figure comes
     from the Act, not the Constitution.
3. **s11(1) and s11(3) are the grants.** Sub-sections (2) and (4) are non-exhaustive. Schedule 9
   items 1, 4, 8 and 9 have no s11(4) heading, but they are still local powers.
4. **"Subject to federal and provincial law"** covers all of s11(4). In s11(2) it appears only on
   c.2, d.1, d.10, g.5 and p.1.
5. **Exclusive and concurrent duplicates:**
   - s11.2.s.2 = s11.4.c.2;
   - f.3 ≈ g.1;
   - v.2 ≈ s11.4.h;
   - j.13 / j.14 / j.16 / j.18 ≈ e.23–e.26.

   The Constitution repeats "water supply" and "irrigation" (sch8 and sch9.5), and "social security"
   (sch5.32 and sch9.10).
6. **Exclusive-list overlaps for property C2:** cooperatives (sch5.28, sch6.2, sch8.2), FM (sch6.3,
   sch8.3), and several taxes (sch6.4, sch8.4).
7. **s11.4.l has no Schedule 9 item**, although it sits in the concurrent sub-section.
8. **s11(5) rests on the statute alone.** Its leaves, except a.3, are C3 witnesses. c.2 applies to
   metropolitan cities only.
9. **Coordination is not power** in s11.2.n.4, n.5, o.12 and p.4. s11.8 needs provincial
   consultation (no veto) and prior Government of Nepal approval (a veto).
10. **s11(6) delegation** needs a law made by the delegating level, and covers only that level's own
    matters.

## Disputes and preferred positions

| Dispute | Preferred position |
|---|---|
| C-excl | `A_disability` |
| s11_5-additional-validity | `B_valid_within_federal_competence` |
| s11_4-subject-to | `A_paramountcy_extended_to_acts` |
| s11_2-subject-to-on-exclusive | `A_overlap_paramountcy` |
| overlap-exclusive-vs-concurrent | `C_by_constitutional_matter` |
| s11_7-local-lawmaking-scope | `A_read_down` |

## Uncovered leaves (property C3 witnesses)

There are 23:

- **s11.2:** d.4, g.6, g.10, h.19, j.10, k.4, n.1, n.3, q.6, q.7, q.8.
- **s11.4:** k.1, k.3, l.1, l.2.
- **s11.5:** a.1, a.2, b.1, b.2, c.1, c.2, d.1, d.2.
