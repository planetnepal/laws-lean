# Mismatches against expected cases (Z3 arm)

Answers: 956; matching: 952; not matching: 4; unsettled answers: 52; unsupported: 3.

## C-sch5.35-federation {}

- expected: `{"power_from_this_item": true, "kind": "exclusive", "yields_to": []}`
- ours: `{"unsupported": "sch5.35 is not a matter in this encoding"}`
- note: grants/prevails/overlaps evaluated in the Z3 model of arts 57-58, sch5-9 and matters.json
- diagnosis: TODO

## C-sch5.35-province {}

- expected: `{"power_from_this_item": false, "overlapping_items_that_give_power": []}`
- ours: `{"unsupported": "sch5.35 is not a matter in this encoding"}`
- note: grants/prevails/overlaps evaluated in the Z3 model of arts 57-58, sch5-9 and matters.json
- diagnosis: TODO

## C-sch5.35-local {}

- expected: `{"power_from_this_item": false, "overlapping_items_that_give_power": []}`
- ours: `{"unsupported": "sch5.35 is not a matter in this encoding"}`
- note: grants/prevails/overlaps evaluated in the Z3 model of arts 57-58, sch5-9 and matters.json
- diagnosis: TODO

## C-law-12 {"C2-s11.7": "delegated-legislation"}

- expected: `{"law": "valid"}`
- ours: `{"law": "invalid"}`
- note: input as translated: {"enacted_by": "local", "matters": ["UNLISTED"], "other_level": null, "conflict": false, "other_head": null, "delegating_law": false, "assigned_function": "s11.4.l"}
- diagnosis: TODO

