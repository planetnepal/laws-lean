# Mismatches against expected cases (Z3 arm)

Answers: 956; matching: 939; not matching: 17; unsettled answers: 52; unsupported: 0.

## F2-2082-83-individual-exempt-1 {}

- expected: `{"tax": 0}`
- ours: `{"tax": "1/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-49999999 {}

- expected: `{"tax": 0}`
- ours: `{"tax": "49999999/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-50000000 {}

- expected: `{"tax": 0}`
- ours: `{"tax": 500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-50000001 {}

- expected: `{"tax": "1/10"}`
- ours: `{"tax": "5000001/10"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-69999999 {}

- expected: `{"tax": "19999999/10"}`
- ours: `{"tax": "24999999/10"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-70000000 {}

- expected: `{"tax": 2000000}`
- ours: `{"tax": 2500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-70000001 {}

- expected: `{"tax": "10000001/5"}`
- ours: `{"tax": "12500001/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-99999999 {}

- expected: `{"tax": "39999999/5"}`
- ours: `{"tax": "42499999/5"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-100000000 {}

- expected: `{"tax": 8000000}`
- ours: `{"tax": 8500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-100000001 {}

- expected: `{"tax": "80000003/10"}`
- ours: `{"tax": "85000003/10"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-199999999 {}

- expected: `{"tax": "379999997/10"}`
- ours: `{"tax": "384999997/10"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-200000000 {}

- expected: `{"tax": 38000000}`
- ours: `{"tax": 38500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-200000001 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "950000009/25"}`
- ours: `{"tax": "962500009/25"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-499999999 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "3649999991/25"}`
- ours: `{"tax": "3662499991/25"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-500000000 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 146000000}`
- ours: `{"tax": 146500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-500000001 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": "14600000039/100"}`
- ours: `{"tax": "14650000039/100"}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

## F2-2082-83-individual-exempt-100000000000 {"F2-surcharge": "pct-of-rate"}

- expected: `{"tax": 38951000000}`
- ours: `{"tax": 38951500000}`
- note: Optimize min/max of the tax over the gap variables; equal -> tax
- diagnosis: TODO

