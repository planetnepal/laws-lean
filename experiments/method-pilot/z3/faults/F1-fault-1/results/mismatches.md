# Mismatches against expected cases (Z3 arm)

Answers: 956; matching: 951; not matching: 5; unsettled answers: 52; unsupported: 3.

## F1-s6.2-19 {"F1-round": "holder-keeps"}

- expected: `{"shares": {"federation": 15, "province": 2, "local": 2}}`
- ours: `{"shares": {"federation": 14, "province": 2, "local": 3}}`
- note: conventions ['holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6.2-1000003 {"F1-round": "largest-remainder"}

- expected: `{"shares": {"federation": 700002, "province": 150001, "local": 150000}}`
- ours: `{"unsupported": "no allocation satisfies the rules (core ['F1-round=largest-remainder@s6.2', 's6.2:floor'])"}`
- note: no allocation satisfies the rules (core ['F1-round=largest-remainder@s6.2', 's6.2:floor'])
- diagnosis: TODO

## F1-s6.2-1000003 {"F1-round": "holder-keeps"}

- expected: `{"shares": {"federation": 700003, "province": 150000, "local": 150000}}`
- ours: `{"shares": {"federation": 690003, "province": 150000, "local": 160000}}`
- note: conventions ['holder-keeps'] agree; unique=True
- diagnosis: TODO

## F1-s6.2-100000000000000 {}

- expected: `{"shares": {"federation": 70000000000000, "province": 15000000000000, "local": 15000000000000}}`
- ours: `{"unsupported": "[('largest-remainder', {'unsat': ['F1-round=largest-remainder@s6.2', 's6.2:floor']}), ('holder-keeps', {'shares': {'federation': 69000000000000, 'province': 15000000000000, 'local': 16000000000000}, 'unique': True})]"}`
- note: [('largest-remainder', {'unsat': ['F1-round=largest-remainder@s6.2', 's6.2:floor']}), ('holder-keeps', {'shares': {'federation': 69000000000000, 'province': 15000000000000, 'local': 16000000000000}, 'unique': True})]
- diagnosis: TODO

## F1-s6.2-100000000000001 {}

- expected: `{"shares": {"federation": 70000000000001, "province": 15000000000000, "local": 15000000000000}}`
- ours: `{"unsupported": "[('largest-remainder', {'unsat': ['F1-round=largest-remainder@s6.2', 's6.2:floor']}), ('holder-keeps', {'shares': {'federation': 69000000000001, 'province': 15000000000000, 'local': 16000000000000}, 'unique': True})]"}`
- note: [('largest-remainder', {'unsat': ['F1-round=largest-remainder@s6.2', 's6.2:floor']}), ('holder-keeps', {'shares': {'federation': 69000000000001, 'province': 15000000000000, 'local': 16000000000000}, 'unique': True})]
- diagnosis: TODO

