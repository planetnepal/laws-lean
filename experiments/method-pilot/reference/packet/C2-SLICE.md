# Slice C2 — Local Government Operation Act 2074, section 11 (functions of local levels)

## Scope

LGOA `s11` and its clauses. All of it is garbled text: read the page images in `pages/`, which
cover pp. 11–32 of `lgoa-2074-ne-lawcommission.pdf`.

## Entries

- One entry for each of the sub-sections `s11.1`–`s11.8`.
- One entry for each lettered heading under them:
  - `s11.2.a`–`s11.2.v`;
  - `s11.4.a`–`s11.4.l`;
  - `s11.5.a`–`s11.5.d`.
- The numbered leaf functions under a heading (e.g. `s11.2.h.1`–`s11.2.h.23`) belong to that
  heading's entry. List every leaf ID in `clause_ids`.

## Keys in `decisions`

- `function_kind`: one of
  - `exclusive_sch8`: the local level's own power, Schedule 8;
  - `concurrent_sch9`: shared, Schedule 9;
  - `additional_assigned`: given by this Act beyond the Schedules, as in s11(5);
  - `delegated`: a function handed down by the federation or a province;
  - `procedural`: how powers are exercised;
  - `other:<text>`.
- `subject_to`: whose law constrains it, as a list. Empty if none is stated.
- `schedule_items`: the Constitution Schedule 8 or 9 item IDs this heading falls under, e.g.
  `["sch8.8"]`, judged from the Constitution clause file. Use `[]` if none fits.
- `uncovered_leaves`: the leaf IDs under this heading that do not appear to fall under any
  Schedule 8 or 9 item, each with a one-line reason. Use `[]` if none.
- `n_leaves`: an integer.

Your `reading` should summarise the leaf functions; you do not need to translate every leaf.

## Disputes

Add `dispute:<name>` entries for genuine questions, for example:
- whether s11(5)'s "additional" functions are valid without a constitutional list;
- whether s11(4)'s "subject to federal and provincial law" limits Schedule 9 powers beyond what
  Articles 57(6) and 57(7) say.

For the Schedule 8 and 9 items, read the Constitution clause file named in BRIEF.md.
