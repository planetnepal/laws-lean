# Mismatches against expected cases (Z3 arm)

Answers: 956; matching: 826; not matching: 130; unsettled answers: 22; unsupported: 126.

## F2-2082-83-individual-employment-50000001 {}

- expected: `{"tax": "5000001/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 50000001, 'employment_income': 50000001, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-69999999 {}

- expected: `{"tax": "24999999/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 69999999, 'employment_income': 69999999, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-70000000 {}

- expected: `{"tax": 2500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 70000000, 'employment_income': 70000000, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-70000001 {}

- expected: `{"tax": "12500001/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 70000001, 'employment_income': 70000001, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-99999999 {}

- expected: `{"tax": "42499999/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 99999999, 'employment_income': 99999999, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-100000000 {}

- expected: `{"tax": 8500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 100000000, 'employment_income': 100000000, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-100000001 {}

- expected: `{"tax": "85000003/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 100000001, 'employment_income': 100000001, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-199999999 {}

- expected: `{"tax": "384999997/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 199999999, 'employment_income': 199999999, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-200000000 {}

- expected: `{"tax": 38500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 200000000, 'employment_income': 200000000, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-200000001 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "962500009/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 200000001, 'employment_income': 200000001, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-499999999 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "3662499991/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 499999999, 'employment_income': 499999999, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-500000000 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 146500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-employment', 'schedule': 'individual', 'taxable_income': 500000000, 'employment_income': 500000000, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-50000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "5000001/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 50000001, 'employment_income': 0, 'other_income': 50000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-50000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "1/10", "max": "5000001/10"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 50000001, 'employment_income': 0, 'other_income': 50000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-50000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "5000001/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 50000001, 'employment_income': 0, 'other_income': 50000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-69999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "24999999/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 69999999, 'employment_income': 0, 'other_income': 69999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-69999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "19999999/10", "max": "24999999/10"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 69999999, 'employment_income': 0, 'other_income': 69999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-69999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "24999999/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 69999999, 'employment_income': 0, 'other_income': 69999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 2500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 70000000, 'employment_income': 0, 'other_income': 70000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 2000000, "max": 2500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 70000000, 'employment_income': 0, 'other_income': 70000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 2500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 70000000, 'employment_income': 0, 'other_income': 70000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "12500001/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 70000001, 'employment_income': 0, 'other_income': 70000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "10000001/5", "max": "12500001/5"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 70000001, 'employment_income': 0, 'other_income': 70000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "12500001/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 70000001, 'employment_income': 0, 'other_income': 70000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-80000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 4500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 80000000, 'employment_income': 0, 'other_income': 80000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-80000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 4000000, "max": 4500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 80000000, 'employment_income': 0, 'other_income': 80000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-80000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 4500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 80000000, 'employment_income': 0, 'other_income': 80000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-90000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 6500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 90000000, 'employment_income': 0, 'other_income': 90000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-90000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 6000000, "max": 6500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 90000000, 'employment_income': 0, 'other_income': 90000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-90000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 6500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 90000000, 'employment_income': 0, 'other_income': 90000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-99999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "42499999/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 99999999, 'employment_income': 0, 'other_income': 99999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-99999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "39999999/5", "max": "42499999/5"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 99999999, 'employment_income': 0, 'other_income': 99999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-99999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "42499999/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 99999999, 'employment_income': 0, 'other_income': 99999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 8500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 100000000, 'employment_income': 0, 'other_income': 100000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 8000000, "max": 8500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 100000000, 'employment_income': 0, 'other_income': 100000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 8500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 100000000, 'employment_income': 0, 'other_income': 100000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "85000003/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 100000001, 'employment_income': 0, 'other_income': 100000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "80000003/10", "max": "85000003/10"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 100000001, 'employment_income': 0, 'other_income': 100000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "85000003/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 100000001, 'employment_income': 0, 'other_income': 100000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-120000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 14500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 120000000, 'employment_income': 0, 'other_income': 120000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-120000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 14000000, "max": 14500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 120000000, 'employment_income': 0, 'other_income': 120000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-120000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 14500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 120000000, 'employment_income': 0, 'other_income': 120000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-199999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "384999997/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 199999999, 'employment_income': 0, 'other_income': 199999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-199999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "379999997/10", "max": "384999997/10"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 199999999, 'employment_income': 0, 'other_income': 199999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-199999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "384999997/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 199999999, 'employment_income': 0, 'other_income': 199999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-200000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 38500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 200000000, 'employment_income': 0, 'other_income': 200000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-200000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 38000000, "max": 38500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 200000000, 'employment_income': 0, 'other_income': 200000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-200000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 38500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 200000000, 'employment_income': 0, 'other_income': 200000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-200000001 {"F2-first-band-scope": "all-income", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "962500009/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 200000001, 'employment_income': 0, 'other_income': 200000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-200000001 {"F2-first-band-scope": "employment-only", "F2-surcharge": "pct-of-rate"}

- expected: `{"unsettled": {"min": "950000009/25", "max": "962500009/25"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 200000001, 'employment_income': 0, 'other_income': 200000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-200000001 {"F2-first-band-scope": "literal-cliff", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "962500009/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 200000001, 'employment_income': 0, 'other_income': 200000001, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-499999999 {"F2-first-band-scope": "all-income", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "3662499991/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 499999999, 'employment_income': 0, 'other_income': 499999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-499999999 {"F2-first-band-scope": "employment-only", "F2-surcharge": "pct-of-rate"}

- expected: `{"unsettled": {"min": "3649999991/25", "max": "3662499991/25"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 499999999, 'employment_income': 0, 'other_income': 499999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-499999999 {"F2-first-band-scope": "literal-cliff", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "3662499991/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 499999999, 'employment_income': 0, 'other_income': 499999999, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-500000000 {"F2-first-band-scope": "all-income", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 146500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 500000000, 'employment_income': 0, 'other_income': 500000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-500000000 {"F2-first-band-scope": "employment-only", "F2-surcharge": "pct-of-rate"}

- expected: `{"unsettled": {"min": 146000000, "max": 146500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 500000000, 'employment_income': 0, 'other_income': 500000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-500000000 {"F2-first-band-scope": "literal-cliff", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 146500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-other', 'schedule': 'individual', 'taxable_income': 500000000, 'employment_income': 0, 'other_income': 500000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-500000001 {"F2-first-band-scope": "employment-only", "F2-surcharge": "pct-of-rate"}

- expected: `{"unsettled": {"min": "14600000039/100", "max": "14650000039/100"}}`
- ours: `{"unsettled": {"min": "14150000039/100", "max": "14650000039/100"}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000000000 {"F2-first-band-scope": "employment-only", "F2-surcharge": "pct-of-rate"}

- expected: `{"unsettled": {"min": 38951000000, "max": 38951500000}}`
- ours: `{"unsettled": {"min": 38946500000, "max": 38951500000}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-50000001 {}

- expected: `{"tax": "1/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 50000001, 'employment_income': 50000001, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-69999999 {}

- expected: `{"tax": "19999999/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 69999999, 'employment_income': 69999999, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-70000000 {}

- expected: `{"tax": 2000000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 70000000, 'employment_income': 70000000, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-70000001 {}

- expected: `{"tax": "10000001/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 70000001, 'employment_income': 70000001, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-99999999 {}

- expected: `{"tax": "39999999/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 99999999, 'employment_income': 99999999, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-100000000 {}

- expected: `{"tax": 8000000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 100000000, 'employment_income': 100000000, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-100000001 {}

- expected: `{"tax": "80000003/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 100000001, 'employment_income': 100000001, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-199999999 {}

- expected: `{"tax": "379999997/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 199999999, 'employment_income': 199999999, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-200000000 {}

- expected: `{"tax": 38000000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 200000000, 'employment_income': 200000000, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-200000001 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "950000009/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 200000001, 'employment_income': 200000001, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-499999999 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "3649999991/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 499999999, 'employment_income': 499999999, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-500000000 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 146000000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'individual-exempt', 'schedule': 'individual', 'taxable_income': 500000000, 'employment_income': 500000000, 'other_income': 0, 'first_band_exempt': 'all', 'womens_rebate': False} {'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-500000001 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "14600000039/100"}`
- ours: `{"tax": "14150000039/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-100000000000 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 38951000000}`
- ours: `{"tax": 38946500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-50000001 {}

- expected: `{"tax": "45000009/100"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 50000001, 'employment_income': 50000001, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-69999999 {}

- expected: `{"tax": "224999991/100"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 69999999, 'employment_income': 69999999, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-70000000 {}

- expected: `{"tax": 2250000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 70000000, 'employment_income': 70000000, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-70000001 {}

- expected: `{"tax": "112500009/50"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 70000001, 'employment_income': 70000001, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-99999999 {}

- expected: `{"tax": "382499991/50"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 99999999, 'employment_income': 99999999, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-100000000 {}

- expected: `{"tax": 7650000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 100000000, 'employment_income': 100000000, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-100000001 {}

- expected: `{"tax": "765000027/100"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 100000001, 'employment_income': 100000001, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-199999999 {}

- expected: `{"tax": "3464999973/100"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 199999999, 'employment_income': 199999999, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-200000000 {}

- expected: `{"tax": 34650000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 200000000, 'employment_income': 200000000, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-200000001 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "8662500081/250"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 200000001, 'employment_income': 200000001, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-499999999 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "32962499919/250"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 499999999, 'employment_income': 499999999, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-500000000 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 131850000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-remuneration', 'schedule': 'individual', 'taxable_income': 500000000, 'employment_income': 500000000, 'other_income': 0, 'first_band_exempt': 'none', 'womens_rebate': True} {'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-50000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "5000001/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 50000001, 'employment_income': 40000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-50000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "4000001/10", "max": "5000001/10"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 50000001, 'employment_income': 40000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-50000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "5000001/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 50000001, 'employment_income': 40000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-69999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "24999999/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 69999999, 'employment_income': 59999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-69999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "23999999/10", "max": "24999999/10"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 69999999, 'employment_income': 59999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-69999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "24999999/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 69999999, 'employment_income': 59999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 2500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 70000000, 'employment_income': 60000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 2400000, "max": 2500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 70000000, 'employment_income': 60000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 2500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 70000000, 'employment_income': 60000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "12500001/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 70000001, 'employment_income': 60000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "12000001/5", "max": "12500001/5"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 70000001, 'employment_income': 60000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "12500001/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 70000001, 'employment_income': 60000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-80000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 4500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 80000000, 'employment_income': 70000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-80000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 4400000, "max": 4500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 80000000, 'employment_income': 70000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-80000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 4500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 80000000, 'employment_income': 70000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-90000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 6500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 90000000, 'employment_income': 80000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-90000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 6400000, "max": 6500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 90000000, 'employment_income': 80000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-90000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 6500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 90000000, 'employment_income': 80000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-99999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "42499999/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 99999999, 'employment_income': 89999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-99999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "41999999/5", "max": "42499999/5"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 99999999, 'employment_income': 89999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-99999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "42499999/5"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 99999999, 'employment_income': 89999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-100000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 8500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 100000000, 'employment_income': 90000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-100000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 8400000, "max": 8500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 100000000, 'employment_income': 90000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-100000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 8500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 100000000, 'employment_income': 90000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-100000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "85000003/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 100000001, 'employment_income': 90000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-100000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "84000003/10", "max": "85000003/10"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 100000001, 'employment_income': 90000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-100000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "85000003/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 100000001, 'employment_income': 90000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-120000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 14500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 120000000, 'employment_income': 110000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-120000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 14400000, "max": 14500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 120000000, 'employment_income': 110000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-120000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 14500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 120000000, 'employment_income': 110000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-199999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "384999997/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 199999999, 'employment_income': 189999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-199999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "383999997/10", "max": "384999997/10"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 199999999, 'employment_income': 189999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-199999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "384999997/10"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 199999999, 'employment_income': 189999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-200000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 38500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 200000000, 'employment_income': 190000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-200000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 38400000, "max": 38500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 200000000, 'employment_income': 190000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-200000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 38500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 200000000, 'employment_income': 190000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-200000001 {"F2-first-band-scope": "all-income", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "962500009/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 200000001, 'employment_income': 190000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-200000001 {"F2-first-band-scope": "employment-only", "F2-surcharge": "pct-of-rate"}

- expected: `{"unsettled": {"min": "960000009/25", "max": "962500009/25"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 200000001, 'employment_income': 190000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-200000001 {"F2-first-band-scope": "literal-cliff", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "962500009/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 200000001, 'employment_income': 190000001, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-499999999 {"F2-first-band-scope": "all-income", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "3662499991/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 499999999, 'employment_income': 489999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-499999999 {"F2-first-band-scope": "employment-only", "F2-surcharge": "pct-of-rate"}

- expected: `{"unsettled": {"min": "3659999991/25", "max": "3662499991/25"}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 499999999, 'employment_income': 489999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-499999999 {"F2-first-band-scope": "literal-cliff", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "3662499991/25"}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 499999999, 'employment_income': 489999999, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-500000000 {"F2-first-band-scope": "all-income", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 146500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 500000000, 'employment_income': 490000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'all-income', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-500000000 {"F2-first-band-scope": "employment-only", "F2-surcharge": "pct-of-rate"}

- expected: `{"unsettled": {"min": 146400000, "max": 146500000}}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 500000000, 'employment_income': 490000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'employment-only', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-500000000 {"F2-first-band-scope": "literal-cliff", "F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 146500000}`
- ours: `{"unsupported": "RuntimeError: unsat for {'status': 'woman-mixed', 'schedule': 'individual', 'taxable_income': 500000000, 'employment_income': 490000000, 'other_income': 10000000, 'first_band_exempt': 'none', 'womens_rebate': False} {'F2-first-band-scope': 'literal-cliff', 'F2-surcharge': 'pct-of-rate'}"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

