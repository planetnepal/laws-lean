# Mismatches against expected cases (Z3 arm)

Answers: 956; matching: 952; not matching: 4; unsettled answers: 52; unsupported: 0.

## C-sch5.22-federation {}

- expected: `{"power_from_this_item": true, "kind": "exclusive", "yields_to": []}`
- ours: `{"power_from_this_item": false, "overlapping_items_that_give_power": []}`
- note: grants/prevails/overlaps evaluated in the Z3 model of arts 57-58, sch5-9 and matters.json
- diagnosis: TODO

## C-sch5.22-province {}

- expected: `{"power_from_this_item": false, "overlapping_items_that_give_power": []}`
- ours: `{"power_from_this_item": true, "kind": "exclusive", "yields_to": []}`
- note: grants/prevails/overlaps evaluated in the Z3 model of arts 57-58, sch5-9 and matters.json
- diagnosis: TODO

## C-law-01 {}

- expected: `{"law": "valid"}`
- ours: `{"law": "invalid"}`
- note: input as translated: {"enacted_by": "federation", "matters": ["sch5.22"], "other_level": null, "conflict": false, "other_head": null, "delegating_law": false, "assigned_function": null}
- diagnosis: TODO

## C-law-04 {"C-excl": "A"}

- expected: `{"law": "invalid"}`
- ours: `{"law": "valid"}`
- note: input as translated: {"enacted_by": "province", "matters": ["sch5.22"], "other_level": null, "conflict": false, "other_head": null, "delegating_law": false, "assigned_function": null}
- diagnosis: TODO

