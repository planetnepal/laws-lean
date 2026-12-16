# Mismatches against expected cases (Z3 arm)

Answers: 956; matching: 954; not matching: 2; unsettled answers: 52; unsupported: 0.

## C-sch5.25-province {}

- expected: `{"power_from_this_item": false, "overlapping_items_that_give_power": []}`
- ours: `{"power_from_this_item": false, "overlapping_items_that_give_power": ["sch6.21"]}`
- note: grants/prevails/overlaps evaluated in the Z3 model of arts 57-58, sch5-9 and matters.json
- diagnosis: TODO

## C-sch6.21-federation {}

- expected: `{"power_from_this_item": false, "overlapping_items_that_give_power": []}`
- ours: `{"power_from_this_item": false, "overlapping_items_that_give_power": ["sch5.25"]}`
- note: grants/prevails/overlaps evaluated in the Z3 model of arts 57-58, sch5-9 and matters.json
- diagnosis: TODO

