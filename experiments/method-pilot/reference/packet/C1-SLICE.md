# Slice C1 — competence allocation in the Constitution

## Scope

`art57`, `art57.1`–`art57.7`, `art58`, and Schedules 5–9:
- `sch5` (35 items), `sch6` (21), `sch7` (25), `sch8` (22), `sch9` (15), 118 items in all;
- sub-items such as `sch5.1.a` belong to their item's entry.

Article 57 is the anchor. You may consult other Articles for context, such as 109, 197, 221 and
226 (legislative powers), 59 and 60 (financial powers), and 232, 296 and 306. Cite them in
`context_ids`.

## Entries

### One entry for each of `art57.1`–`art57.7` and `art58`

Keys in `decisions`:
- `levels`: a list drawn from `federation`, `province` and `local`.
- `list_kind`: one of
  - `exclusive`;
  - `concurrent`;
  - `residual`;
  - `conflict_rule`.
- `schedule`: e.g. `"sch5"`, or `null`.
- `governing_law`: whose law governs the exercise, as a list.
- `conflict_rule`: one of
  - `none`;
  - `federal_prevails`;
  - `provincial_prevails_over_local`;
  - `other:<text>`.
- `void_extent`: one of `n/a`, `whole_law` or `to_extent_of_inconsistency`.

### One entry for each schedule header (`sch5` … `sch9`)

Keys in `decisions`:
- `levels`;
- `list_kind`;
- `related_articles`: the articles the header cites.

### One entry for each of the 118 items

Keys in `decisions`:
- `levels`.
- `list_kind`.
- `matters`: the item split into its atomic matters, as a list of short English noun phrases in
  the order the Nepali gives them. Split on the Nepali enumeration (commas, र, तथा, वा). Keep a
  qualifier with the matter it qualifies.
- `n_matters`: an integer, the length of `matters`.
- `qualifiers`: words that limit scope, such as "policy", "central", "within the province", "of
  national importance" or "standards". May be empty.
- `is_residual`: true if the item is itself a residual or catch-all clause.

### Disputes

`dispute:C-excl` (protocol §3.2). Candidate readings:
- **A:** listing a matter in an exclusive schedule (5, 6 or 8) confers the power *and* disables
  the other levels, so another level's law on that matter is invalid.
- **B:** a listing only confers power. Only the inconsistency rules make a lower law void, and only
  to the extent of the conflict.

State which one the text supports, and say what Articles 57(6) and 57(7) cover: do they apply to
exclusive lists at all?

`dispute:residual`: how `art58` relates to `sch5.35`. Are they the same rule stated twice? Does
either reach matters that *are* listed but that the Constitution or a law leaves unassigned?

## Watch for

- Items that name the same matter in two schedules (for example, policy in Schedule 5 and
  implementation in Schedule 6). Note them in `notes`. Do not resolve them here.
- Places where the Law Commission English (`en_lawcommission`) differs in meaning from the Nepali,
  such as different list items, modality or scope. Record them in `translation_flags`.
