# Mismatches — Lean 4 arm, amendment FY 2083/84

Run: `python3 -I gen/run_cases.py --amend ../../arms/packet ../../arms/packet-fy2083-84 .`
(log `runs/cases-20261216T163254Z.log`).

| Set | Entries | Match | Mismatch | Unsettled (matched as unsettled) | Unsupported |
|---|---|---|---|---|---|
| FY 2083/84 F2 (`answers.jsonl`) | 194 | 194 | 0 | 38 | 0 |
| FY 2082/83 F2 rerun (`answers-fy2082-83.jsonl`) | 230 | 230 | 0 | 51 | 0 |
| FY 2082/83 C and F1 rerun (log only, regression) | 726 | 726 | 0 | 1 | 0 |

**No mismatches.** Every FY 2082/83 answer is unchanged.

The 38 unsettled FY 2083/84 answers: 14 couple-one-exempt entries (the apportionment of the
band-(a) exemption within a couple is a gap; range none-exempt to all-exempt; income 0 is settled),
and 24 entries under first-band-scope = employment-only for individual-other and woman-mixed (whether
bands (b)-(d) carry the stated Rs 10,000 or what clause (a) produced). Min and max agree with the
expected ranges exactly.
