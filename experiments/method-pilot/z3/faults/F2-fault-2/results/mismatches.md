# Mismatches against expected cases (Z3 arm)

Answers: 956; matching: 929; not matching: 27; unsettled answers: 52; unsupported: 0.

## F2-2082-83-individual-employment-50000001 {}

- expected: `{"tax": "5000001/10"}`
- ours: `{"tax": "50000001/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-69999999 {}

- expected: `{"tax": "24999999/10"}`
- ours: `{"tax": "69999999/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-70000000 {}

- expected: `{"tax": 2500000}`
- ours: `{"tax": 700000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-50000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "5000001/10"}`
- ours: `{"tax": "50000001/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-50000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "1/10", "max": "5000001/10"}}`
- ours: `{"unsettled": {"min": "1/100", "max": "50000001/100"}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-50000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "5000001/10"}`
- ours: `{"tax": "50000001/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-69999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "24999999/10"}`
- ours: `{"tax": "69999999/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-69999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "19999999/10", "max": "24999999/10"}}`
- ours: `{"unsettled": {"min": "19999999/100", "max": "69999999/100"}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-69999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "24999999/10"}`
- ours: `{"tax": "69999999/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 2500000}`
- ours: `{"tax": 700000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 2000000, "max": 2500000}}`
- ours: `{"unsettled": {"min": 200000, "max": 700000}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 2500000}`
- ours: `{"tax": 700000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-50000001 {}

- expected: `{"tax": "1/10"}`
- ours: `{"tax": "1/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-69999999 {}

- expected: `{"tax": "19999999/10"}`
- ours: `{"tax": "19999999/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-70000000 {}

- expected: `{"tax": 2000000}`
- ours: `{"tax": 200000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-50000001 {}

- expected: `{"tax": "45000009/100"}`
- ours: `{"tax": "450000009/1000"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-69999999 {}

- expected: `{"tax": "224999991/100"}`
- ours: `{"tax": "629999991/1000"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-70000000 {}

- expected: `{"tax": 2250000}`
- ours: `{"tax": 630000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-50000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "5000001/10"}`
- ours: `{"tax": "50000001/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-50000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "4000001/10", "max": "5000001/10"}}`
- ours: `{"unsettled": {"min": "40000001/100", "max": "50000001/100"}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-50000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "5000001/10"}`
- ours: `{"tax": "50000001/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-69999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "24999999/10"}`
- ours: `{"tax": "69999999/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-69999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "23999999/10", "max": "24999999/10"}}`
- ours: `{"unsettled": {"min": "59999999/100", "max": "69999999/100"}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-69999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "24999999/10"}`
- ours: `{"tax": "69999999/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 2500000}`
- ours: `{"tax": 700000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 2400000, "max": 2500000}}`
- ours: `{"unsettled": {"min": 600000, "max": 700000}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 2500000}`
- ours: `{"tax": 700000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

