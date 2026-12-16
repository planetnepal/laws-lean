# Fixture: two overlapping bands

The FY 2083/84 band table of `data/rules/np/f2/fy2083-84/`, with one number changed: clause (c) ends at
Rs 12 lakh instead of Rs 25 lakh (`sch1-1-1-c.rule`, `band_to(fy2083_84, individual, c, 1200000)`).
Band (c) is then empty and band (d), which starts where (c) ends, overlaps band (b) from Rs 12 lakh to
Rs 15 lakh: for an income there, clauses (b) and (d) state different taxes, so the rules have no
answer. The Z3 checker's totality check must report this with an input in that range
(`tests/test_z3_checker.py`).
