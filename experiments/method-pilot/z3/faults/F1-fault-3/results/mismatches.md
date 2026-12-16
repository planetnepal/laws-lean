# Mismatches against expected cases (Z3 arm)

Answers: 956; matching: 926; not matching: 30; unsettled answers: 52; unsupported: 0.

## F1-s5.2-1 {}

- expected: `{"shares": {"province": 0, "local": 1}}`
- ours: `{"shares": {"province": 0, "local": 0}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s5.2-19 {"F1-round": "largest-remainder"}

- expected: `{"shares": {"province": 8, "local": 11}}`
- ours: `{"shares": {"province": 7, "local": 11}}`
- note: conventions ['largest-remainder'] agree; unique=True
- diagnosis: TODO

## F1-s5.2-19 {"F1-round": "holder-keeps"}

- expected: `{"shares": {"province": 7, "local": 12}}`
- ours: `{"shares": {"province": 7, "local": 11}}`
- note: conventions ['holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s5.2-21 {}

- expected: `{"shares": {"province": 8, "local": 13}}`
- ours: `{"shares": {"province": 8, "local": 12}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s5.2-1000003 {}

- expected: `{"shares": {"province": 400001, "local": 600002}}`
- ours: `{"shares": {"province": 400001, "local": 600001}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s5.2-100000000000001 {}

- expected: `{"shares": {"province": 40000000000000, "local": 60000000000001}}`
- ours: `{"shares": {"province": 40000000000000, "local": 60000000000000}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6.2-1 {}

- expected: `{"shares": {"federation": 1, "province": 0, "local": 0}}`
- ours: `{"shares": {"federation": 0, "province": 0, "local": 0}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6.2-19 {"F1-round": "largest-remainder"}

- expected: `{"shares": {"federation": 13, "province": 3, "local": 3}}`
- ours: `{"shares": {"federation": 13, "province": 2, "local": 2}}`
- note: conventions ['largest-remainder'] agree; unique=True
- diagnosis: TODO

## F1-s6.2-19 {"F1-round": "holder-keeps"}

- expected: `{"shares": {"federation": 15, "province": 2, "local": 2}}`
- ours: `{"shares": {"federation": 13, "province": 2, "local": 2}}`
- note: conventions ['holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6.2-21 {}

- expected: `{"shares": {"federation": 15, "province": 3, "local": 3}}`
- ours: `{"shares": {"federation": 14, "province": 3, "local": 3}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6.2-1000003 {"F1-round": "largest-remainder"}

- expected: `{"shares": {"federation": 700002, "province": 150001, "local": 150000}}`
- ours: `{"shares": {"federation": 700002, "province": 150000, "local": 150000}}`
- note: conventions ['largest-remainder'] agree; unique=True
- diagnosis: TODO

## F1-s6.2-1000003 {"F1-round": "holder-keeps"}

- expected: `{"shares": {"federation": 700003, "province": 150000, "local": 150000}}`
- ours: `{"shares": {"federation": 700002, "province": 150000, "local": 150000}}`
- note: conventions ['holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6.2-100000000000001 {}

- expected: `{"shares": {"federation": 70000000000001, "province": 15000000000000, "local": 15000000000000}}`
- ours: `{"shares": {"federation": 70000000000000, "province": 15000000000000, "local": 15000000000000}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6a.2-1 {}

- expected: `{"shares": {"province": 1, "local": 0}}`
- ours: `{"shares": {"province": 0, "local": 0}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6a.2-19 {"F1-round": "largest-remainder"}

- expected: `{"shares": {"province": 11, "local": 8}}`
- ours: `{"shares": {"province": 11, "local": 7}}`
- note: conventions ['largest-remainder'] agree; unique=True
- diagnosis: TODO

## F1-s6a.2-19 {"F1-round": "holder-keeps"}

- expected: `{"shares": {"province": 12, "local": 7}}`
- ours: `{"shares": {"province": 11, "local": 7}}`
- note: conventions ['holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6a.2-21 {}

- expected: `{"shares": {"province": 13, "local": 8}}`
- ours: `{"shares": {"province": 12, "local": 8}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6a.2-1000003 {}

- expected: `{"shares": {"province": 600002, "local": 400001}}`
- ours: `{"shares": {"province": 600001, "local": 400001}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6a.2-100000000000001 {}

- expected: `{"shares": {"province": 60000000000001, "local": 40000000000000}}`
- ours: `{"shares": {"province": 60000000000000, "local": 40000000000000}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s7.2-1 {}

- expected: `{"shares": {"federation": 1, "province": 0, "local": 0}}`
- ours: `{"shares": {"federation": 0, "province": 0, "local": 0}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s7.2-19 {"F1-round": "largest-remainder"}

- expected: `{"shares": {"federation": 9, "province": 5, "local": 5}}`
- ours: `{"shares": {"federation": 9, "province": 4, "local": 4}}`
- note: conventions ['largest-remainder'] agree; unique=True
- diagnosis: TODO

## F1-s7.2-19 {"F1-round": "holder-keeps"}

- expected: `{"shares": {"federation": 11, "province": 4, "local": 4}}`
- ours: `{"shares": {"federation": 9, "province": 4, "local": 4}}`
- note: conventions ['holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s7.2-21 {}

- expected: `{"shares": {"federation": 11, "province": 5, "local": 5}}`
- ours: `{"shares": {"federation": 10, "province": 5, "local": 5}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s7.2-1000003 {"F1-round": "largest-remainder"}

- expected: `{"shares": {"federation": 500001, "province": 250001, "local": 250001}}`
- ours: `{"shares": {"federation": 500001, "province": 250000, "local": 250000}}`
- note: conventions ['largest-remainder'] agree; unique=True
- diagnosis: TODO

## F1-s7.2-1000003 {"F1-round": "holder-keeps"}

- expected: `{"shares": {"federation": 500003, "province": 250000, "local": 250000}}`
- ours: `{"shares": {"federation": 500001, "province": 250000, "local": 250000}}`
- note: conventions ['holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s7.2-100000000000001 {}

- expected: `{"shares": {"federation": 50000000000001, "province": 25000000000000, "local": 25000000000000}}`
- ours: `{"shares": {"federation": 50000000000000, "province": 25000000000000, "local": 25000000000000}}`
- note: conventions ['largest-remainder', 'holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-royalty-three-locals-equal {"F1-round": "largest-remainder"}

- expected: `{"shares": {"federation": 5000000000, "P1": 2500000000, "M1": 833333334, "M2": 833333333, "M3": 833333333}}`
- ours: `{"shares": {"federation": 5000000000, "P1": 2500000000, "M1": 833333333, "M2": 833333333, "M3": 833333333}}`
- note: conventions ['largest-remainder'] agree; unique=True
- diagnosis: TODO

## F1-royalty-two-provinces-2-1 {"F1-round": "largest-remainder"}

- expected: `{"shares": {"federation": 5000000000, "P1": 1666666667, "P2": 833333333, "M1": 1250000000, "M2": 1250000000}}`
- ours: `{"shares": {"federation": 5000000000, "P1": 1666666666, "P2": 833333333, "M1": 1250000000, "M2": 1250000000}}`
- note: conventions ['largest-remainder'] agree; unique=True
- diagnosis: TODO

## F1-royalty-small-pool-three-locals {"F1-round": "largest-remainder"}

- expected: `{"shares": {"federation": 11, "P1": 5, "M1": 2, "M2": 2, "M3": 1}}`
- ours: `{"shares": {"federation": 10, "P1": 5, "M1": 1, "M2": 1, "M3": 1}}`
- note: conventions ['largest-remainder'] agree; unique=True
- diagnosis: TODO

## F1-royalty-small-pool-three-locals {"F1-round": "holder-keeps"}

- expected: `{"shares": {"federation": 13, "P1": 5, "M1": 1, "M2": 1, "M3": 1}}`
- ours: `{"shares": {"federation": 12, "P1": 5, "M1": 1, "M2": 1, "M3": 1}}`
- note: conventions ['holder-keeps'] agree; unique=True
- diagnosis: TODO

