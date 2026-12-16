# Method pilot: reference interpretation and matter ontology

These are the inputs that every arm (Lean 4, Z3, clingo, Catala) is built and tested against.
They are frozen before any encoding starts (protocol §3). Tasks:
- `laws-lean-dh0.7.9`: the reference interpretation;
- `laws-lean-dh0.7.10`: the matter ontology.

**Status:** signed off in `signoffs.toml`, except six disputes that are with counsel
(`consult/`). Until each is signed, encoders keep all its named alternatives as switchable readings.

## Files

| File | What it is |
|---|---|
| `interpretation.md` | Reconciled reading per pinned provision, the disputes with named alternatives, and sign-off status. Generated; do not edit. |
| `reconcile.toml` | The reconciler's judgements: the disputes, the readers' positions, the recommendations, and per-entry differences. |
| `signoffs.toml` | The reviewer's decisions. One entry per signed decision. |
| `readings/A/*.jsonl`, `readings/B/*.jsonl` | The two independent readings, verbatim, with each reader's notes. |
| `matters.json` | The matter ontology: 118 nodes, edges, and LGOA s11 links. |
| `matters-review.md` | The sign-off view of `matters.json`. Generated. |
| `matters-notes.md` | The ontology drafter's method notes. |
| `packet/` | The exact brief each reader received, and the script that built the reading packets. |
| `build_interpretation.py`, `build_matters_review.py` | Rebuild the generated files. |

To rebuild, run `python experiments/method-pilot/reference/build_interpretation.py`, then
`python experiments/method-pilot/reference/build_matters_review.py`.

## How the readings were made

### Packets

`packet/build_packets.py` built one packet per slice:
- **C1:** Articles 57–58 and Schedules 5–9. 134 clauses, clean Nepali from the MoLJPA DOCX,
  with the Law Commission English.
- **C2:** LGOA s11. 343 clauses, all garbled, with page images pp. 11–32.
- **F1:** IGFA ss5–7 and Schedule 4. 36 clauses, garbled, with page images.
- **F2:** ITA Schedule 1 §1 for both fiscal years. 95 clauses, garbled, with page images for both
  consolidations.

Each packet holds the pinned clause records and PNG renderings of every source page they cite. The
readers were told to treat the page image as the text for every garbled clause, and to use
`text_normalised` only to find their place. The readers confirmed that the repair layer misreads
numbers. For example, it renders दश (10) as दि, चालीस (40) as षालीस, and पन्ध्र (15) as पन्र.

### Readers

- There were eight reader agents: A and B for each slice. A ninth agent drafted the ontology.
- All nine were separate Claude agents (Opus 5.5) launched at the same time.
- Each received the same brief (`packet/BRIEF.md` plus `packet/<slice>-SLICE.md`).
- Each had its own randomly named output folder and was told not to read any other output folder,
  the repo's `docs/`, `app/` or `experiments/`, the alignment queue, or the web.
- None was told that another reader existed.

### Limits on independence

- The isolation was by instruction, not by sandbox.
- Three agents wrote working files outside their own output folders: reader C2-A, reader F2-A
  (`f2work/`) and the ontology drafter (`ontology-build/`). Nothing shows that any agent read
  another's output.
- All readers are the same model, so their agreement overstates what two human lawyers would
  reach (protocol §10).
- The brief named the four known disputes and their candidate readings to every reader, so
  agreement on those points is partly prompted.
- A disagreement here is a strong signal. An agreement is a weak one.

## Agreement between A and B

Agreement was judged per entry on legal substance: effect, quantities, levels, list kind and
preferred readings. Wording differences were ignored. The per-entry exceptions are in
`reconcile.toml`.

| Slice | Entries read by both | Agree in substance | Differ | Notes |
|---|---|---|---|---|
| C1 | 131 | 131 | 0 | All levels, list kinds and residual flags match (515/531 raw decision fields; the rest are wording). In 3 items the matters are split into different numbers of pieces (sch5.3, 5.7, 7.5). |
| C2 | 46 | 46 on function kind | 15 on Schedule 8/9 mapping | Mapping agrees exactly on 31/46; B reads items more broadly. The uncovered-leaf sets share 21 of 31 (Jaccard 0.68). |
| F1 | 32 | 32 | 0 | Every share, every pool and the absence of a rounding rule match. |
| F2 | 27 | 24 | 3 | Every band edge, rate, fixed amount and worked value matches. The 3 differences are the first-band income scope. |

There are 20 named disputes. On 14 the readers prefer the same alternative. The six that need
the reviewer's decision are:

| Dispute | Why it is open |
|---|---|
| F1-round | The readers agree on the law but differ on the convention for test cases. |
| F2-first-band-scope | A and B differ. |
| C2-dup | A and B differ. |
| C3-breadth | A and B differ. |
| F1-dcc | Low confidence, and B states no preference. |
| C2-s11.7 | Raised by one reader only. |

### The four known disputes (protocol §3.2)

| Dispute | A | B | Reconciled |
|---|---|---|---|
| C-excl | A | A | A, through the closed grants in Arts 109, 197 and 221(2), not through the listing itself. |
| F1-round | Law: not stated. Cases: largest remainder. | Law: not stated. Cases: holder keeps the remainder. | Decision needed. |
| F2-surcharge | % of rate (36/39) | % of rate (36/39) | % of rate. |
| F2-1pct | Rate only, per person, disjunctive | Rate only, per income, disjunctive | Rate only. The couple split is a gap in the text. |

## Findings that came out of the readings

- **Corpus defect:** the extractor merges LGOA s11(2)(ट)(11क) into `s11.2.t.11`. It is filed as a bug.
- **Translation errors in the Law Commission English** that the alignment queue did not flag:
  sch5.11, 5.12 (अन्तरदेशीय "Inland"), 5.19, 6.2, 6.4, 7.12 and 7.15. They have been added to the
  dh0.1.5 verdicts.
- **Matters in two exclusive lists:** both readers and the ontology find them. Examples are health
  services (5.16 and 6.9), peace and security (5.4 and 6.1), cooperatives (6.2 and 8.2), FM
  (6.3 and 8.3), and the revenue heads (6.4 and 8.4). Property C2 fails on the literal text.
  The Constitution gives no priority rule for these, so C4 must report "no rule".
- **F1 rounding:** a rounding convention can make F1b fail by itself. With "holder keeps the
  remainder" or "truncate", a share falls as the pool grows on three-way splits. The encoders must
  state their convention.
- **F2 surcharge:** the literal FY 2082/83 surcharge wording admits readings with a Rs 60,000
  cliff at Rs 20 lakh or a Rs 180,000 drop at Rs 50 lakh. These are natural seeds for F2d.
