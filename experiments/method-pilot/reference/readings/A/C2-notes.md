# C2 memo: LGOA 2074, s11

## How I worked

I read the brief, the protocol (§§2–5) and all 22 page images (pp. 11–32, as of 2081-12-18) and treated the images as the text. I used `text_normalised` only to find my place. For Articles 56–60, 214, 217, 221, 226, 228, 232 and 302 and Schedules 5–9, I used the Constitution clause files.

For each heading I:
- matched it to its Schedule 8 or 9 item;
- checked every leaf against that item's words and the other lists;
- recorded the uncovered leaves, using the narrow reading in `dispute:sch8-item-breadth`.

No LGOA English text, so `translation_flags` are empty. `n_leaves` counts terminal functions:
- `s11.2.a` = 13 (clause (2) is a lead-in);
- `s11.2.t` = 13 (see the first point below);
- `s11.4.h` = 0, because the heading itself is the function.

## What I could not read with confidence

- **`s11.2.t.11` hides a clause.** Page 24 prints (11) and a separate (11क), ambulances and fire engines, added by a 2081 amendment. The clause file merges them into `t.11`.
- **Amendments.** Several clauses were amended or inserted (2075 unless noted):
  - `d.6`, `d.7`, `u.7`, `s11.4.b.2`, `s11.4.e.21`, `s11.7`;
  - whole headings `s11.4.l` and `s11.5.d`;
  - `t.11क` (2081).

  I read the text as amended.
- **Text-layer errors fixed from the images.** These include भूमिगत, खर्क, बधशाला, पार्श्व चित्र, मिचाहा, जिपफ्लायर and बसाइँसराइ. None changes a number. The two quantities, 100 W and 1 MW, are spelled out and read cleanly.
- **Arguable coverage calls:**
  - `g.5`, `g.6`, `g.9`, `g.10`;
  - `j.3`, `j.5`, `j.6`;
  - `k.4`;
  - `n.1`, `n.3`;
  - `q.5`–`q.8`;
  - `u.8`;
  - `s11.4.k.1`;
  - `s11.5.a.3`.
- **Firm uncovered calls:**
  - `s11.2.j.10`: intellectual property is federal exclusive (Sch 5.24);
  - `s11.4.l`: no Schedule 8 or 9 item;
  - all of `s11.5`: the Act itself calls these functions "additional".
- **Odd wording.** `s11.4.b.5` says "minimum" price of medicines. Encoded as written.

## What an encoder could get wrong

1. **Leaves are claims, not facts.** Check the leaves of s11(2) and s11(4) against the Schedules (property C3). 
2. **Some functions are listed twice**, under an exclusive heading and a concurrent one:
   - `s11.2.s.2` = `s11.4.c.2`; `s.5` ≈ `c.1`;
   - `f.3` ≈ `g.1`; `v.2` ≈ `s11.4.h`;
   - `j.13`, `j.14`, `j.16`, `j.18` ≈ `e.23`–`e.26`.

   Model each as one matter in two lists, not two matters.
3. **Heading-to-item maps.**
   - s11(2): heading a→Sch 8.1, then in order to v→Sch 8.22.
   - s11(4): a→9.2, b→9.3, c→9.5, d→9.6, e→9.7, f→9.10, g→9.11, h→9.12, i→9.13, j→9.14, k→9.15; l has no item.
   - Schedule 9 items 9.1, 9.4, 9.8 and 9.9 get no s11(4) heading.
   - Letter IDs follow Devanagari order (ञ = j).
4. **"Subject to federal and provincial law" works at two levels.**
   - In s11(4) it covers the whole subsection. I read it as conflict-paramountcy, not a need for an enabling law.
   - In s11(2) it appears on five leaves only: `c.2` (provincial law only), `d.1`, `d.10`, `g.5` and `p.1`. I read it as biting only where another level's list overlaps.
5. **Bounds are inclusive.** FM ≤ 100 W (`c.1`) and hydropower ≤ 1 MW (`s.3`). Urban rail (`s11.5.c.2`) applies only in metropolitan cities.
6. **Coordinating is not deciding.** `n.4`, `n.5`, `g.8`, `p.4` and `s11.4.f.3` give coordination only. Under `s11.8` the province is consulted (not asked to consent), and the federal government must approve in advance.
7. **Catch-all leaves** ("अन्य कार्य", and `a.2.l`, tasks assigned by the executive) stay inside the heading's matter. They add no new matters.
8. **Royalty shares.** Collecting or distributing royalty does not set the shares. IGFA s7 (slice F1) does.
