# Mismatches against expected cases (Z3 arm)

Answers: 956; matching: 917; not matching: 39; unsettled answers: 52; unsupported: 0.

## F2-2082-83-individual-employment-70000001 {}

- expected: `{"tax": "12500001/5"}`
- ours: `{"tax": "17500001/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-99999999 {}

- expected: `{"tax": "42499999/5"}`
- ours: `{"tax": "47499999/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-employment-100000000 {}

- expected: `{"tax": 8500000}`
- ours: `{"tax": 9500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "12500001/5"}`
- ours: `{"tax": "17500001/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "10000001/5", "max": "12500001/5"}}`
- ours: `{"unsettled": {"min": "15000001/5", "max": "17500001/5"}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-70000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "12500001/5"}`
- ours: `{"tax": "17500001/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-80000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 4500000}`
- ours: `{"tax": 5500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-80000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 4000000, "max": 4500000}}`
- ours: `{"unsettled": {"min": 5000000, "max": 5500000}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-80000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 4500000}`
- ours: `{"tax": 5500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-90000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 6500000}`
- ours: `{"tax": 7500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-90000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 6000000, "max": 6500000}}`
- ours: `{"unsettled": {"min": 7000000, "max": 7500000}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-90000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 6500000}`
- ours: `{"tax": 7500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-99999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "42499999/5"}`
- ours: `{"tax": "47499999/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-99999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "39999999/5", "max": "42499999/5"}}`
- ours: `{"unsettled": {"min": "44999999/5", "max": "47499999/5"}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-99999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "42499999/5"}`
- ours: `{"tax": "47499999/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 8500000}`
- ours: `{"tax": 9500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 8000000, "max": 8500000}}`
- ours: `{"unsettled": {"min": 9000000, "max": 9500000}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-other-100000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 8500000}`
- ours: `{"tax": 9500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-70000001 {}

- expected: `{"tax": "10000001/5"}`
- ours: `{"tax": "15000001/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-99999999 {}

- expected: `{"tax": "39999999/5"}`
- ours: `{"tax": "44999999/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-100000000 {}

- expected: `{"tax": 8000000}`
- ours: `{"tax": 9000000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-70000001 {}

- expected: `{"tax": "112500009/50"}`
- ours: `{"tax": "157500009/50"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-99999999 {}

- expected: `{"tax": "382499991/50"}`
- ours: `{"tax": "427499991/50"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-remuneration-100000000 {}

- expected: `{"tax": 7650000}`
- ours: `{"tax": 8550000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000001 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "12500001/5"}`
- ours: `{"tax": "17500001/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000001 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "12000001/5", "max": "12500001/5"}}`
- ours: `{"unsettled": {"min": "17000001/5", "max": "17500001/5"}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-70000001 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "12500001/5"}`
- ours: `{"tax": "17500001/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-80000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 4500000}`
- ours: `{"tax": 5500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-80000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 4400000, "max": 4500000}}`
- ours: `{"unsettled": {"min": 5400000, "max": 5500000}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-80000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 4500000}`
- ours: `{"tax": 5500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-90000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 6500000}`
- ours: `{"tax": 7500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-90000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 6400000, "max": 6500000}}`
- ours: `{"unsettled": {"min": 7400000, "max": 7500000}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-90000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 6500000}`
- ours: `{"tax": 7500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-99999999 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": "42499999/5"}`
- ours: `{"tax": "47499999/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-99999999 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": "41999999/5", "max": "42499999/5"}}`
- ours: `{"unsettled": {"min": "46999999/5", "max": "47499999/5"}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-99999999 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": "42499999/5"}`
- ours: `{"tax": "47499999/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-100000000 {"F2-first-band-scope": "all-income"}

- expected: `{"tax": 8500000}`
- ours: `{"tax": 9500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-100000000 {"F2-first-band-scope": "employment-only"}

- expected: `{"unsettled": {"min": 8400000, "max": 8500000}}`
- ours: `{"unsettled": {"min": 9400000, "max": 9500000}}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-woman-mixed-100000000 {"F2-first-band-scope": "literal-cliff"}

- expected: `{"tax": 8500000}`
- ours: `{"tax": 9500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

