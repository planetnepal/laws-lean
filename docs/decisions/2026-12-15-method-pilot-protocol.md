# Method pilot protocol: Lean 4, Z3, clingo (and Catala) on two slices

- **Date:** 2026-12-15
- **Status:** accepted for the pilot. Thresholds are fixed **before** any encoding starts. A change
  to them after encoding has begun is recorded below under "Amendments" with its reason.
- **Background:** `docs/decisions/2026-12-15-approach-review.md` (findings 1–5) and
  `docs/research/2026-12-15-lean-for-computational-regulation.md`.

## 1. Question

For each kind of provision, which tool should carry the encoding (the primary), which should check
it (secondary), and which should be dropped? For each of Lean 4, Z3 and clingo, the answer must
give *why* and *why not*. Catala is a reference point on the fiscal slices.

The tools are scored **per slice, on what each is for**:
- Lean is not judged on push-button automation.
- Catala is not judged as a verifier.
- clingo is not judged on arithmetic it was never meant to do.

## 2. Slices, pinned to source

Clause IDs follow `app/corpus/FORMAT.md`. Raw files are identified by the sha256 recorded in
`data/versions/sources.d/` (first 16 hex digits shown below).

### C — competence allocation

| Provision | Clause IDs | Source (ne authoritative) |
|---|---|---|
| Distribution of state power | `art57.1`–`art57.7` | MoLJPA consolidated DOCX `b43304745efcd087`; Law Commission English `13e93bd7caf254c4` |
| Residual power | `art58` | same |
| Lists of powers | `sch5` (35 items), `sch6` (21), `sch7` (25), `sch8` (22), `sch9` (15) | same |
| Local functions (validity subjects) | LGOA `s11` and its clauses | Law Commission consolidation `ae35af3dc9b99a19` |

### F1 — intergovernmental revenue sharing

| Provision | Clause IDs | Source |
|---|---|---|
| Fees and taxes kept locally, 60/40 | IGFA `s5.2` | Law Commission consolidation `910c1627f9466f65` |
| VAT and domestic excise pool, 70/15/15 | IGFA `s6` with subsections | same |
| Vehicle tax, 60/40 | IGFA `s6a` | same |
| Royalties, 50/25/25 to the *affected* levels | IGFA `s7`, `sch4.1`–`sch4.5` | same |

### F2 — individual income tax, two fiscal years

| Provision | Clause IDs | Source |
|---|---|---|
| FY 2082/83 bands, couple schedule, surcharges | ITA `sch1.1.1`, `sch1.1.2` (file `ne.fy2082-83`) | IRD consolidation as amended by Finance Act 2082, `8a1ca760b1a0bd02` |
| FY 2083/84 merged bands | ITA `sch1.1.1` (file `ne.fy2083-84`); `sch1.1.2` deleted | Law Commission consolidation `276daf507ae1f763`; Finance Act 2083 `31b21b1a1b55378b`, s.57(26) |
| First-band (social security) exceptions; women's rebate | the proviso to `sch1.1.1.a`; the women's-rebate clause in Schedule 1 (§1(11) in the FY 2082/83 numbering) | same files |

**Out of scope:**
- the VAT Act (arithmetic is trivial; the disputes are about classification);
- equalisation grants (they depend on external data);
- the 2083 Finance Ordinance (it does not touch the Schedule 1 bands).

## 3. Reference interpretation (frozen before encoding)

1. **Two independent readings of every atomic provision.**
   - Reading A and reading B are produced separately, from the Nepali text with the English as aid.
   - They are reconciled into `experiments/method-pilot/reference/interpretation.md`, one entry per
     provision.
   - Each entry gives the reading, the clause IDs, and **named alternatives** for anything
     genuinely disputed. A human signs off each entry.
   - The agreement between A and B is reported (approach review, finding 2).
2. **Disputes already known, kept as alternatives:**
   - **C-excl.** Does listing a matter in Schedule 5 *disable* the provinces? Or does only the
     inconsistency rule for laws make a provincial law void to the extent of the conflict?
   - **F1-round.** The Act does not say how to round a share of a pool that does not divide
     exactly.
   - **F2-surcharge.** Is the FY 2082/83 "additional 20/30 percent of the rate" 36% and 39% at the
     margin, or 20 and 30 percentage points?
   - **F2-1pct.** Which incomes the first-band 1% proviso exempts, and does it apply per person or
     per couple?
3. **No tool's output is ever the oracle.**

## 4. Tool-neutral model

### C

- **Matters `M`:** a curated **matter ontology**. Each schedule item is a node with its source
  span. Curated `same`, `broader` and `overlaps` edges are signed off by a human (approach review,
  finding 4).
- **Levels:** `federation`, `province`, `local`.
- **Powers:**
  - an exclusive list gives `power(level, m)` and, under C-excl reading A, a `disability` for the
    other levels;
  - a concurrent list gives powers to several levels plus the paramountcy rule;
  - `art58` gives the residual power to the federation by default.
- **Validity:** `valid(law)` holds when the enacting level has power over every matter the law
  regulates, or, on concurrent matters, when it does not conflict with a prevailing law.
- **Instruments:** LGOA `s11` functions, plus synthetic laws from §6.

### F1 and F2

- Amounts are integers in **paisa**.
- Every rate is an exact rational.
- Rounding happens only where the reading in §3 says so.

## 5. Properties

Each property is marked **L** (the law requires it; a failure is a defect candidate) or **O** (an
observation reported for human judgement, never called a defect).

| ID | Property | Slice | Kind |
|---|---|---|---|
| C1 | Every matter has at least one competent level; report which matters depend on `art58` alone | C | L |
| C2 | No matter sits in two exclusive lists, directly or through an `overlaps` edge | C | L |
| C3 | Every LGOA `s11` function is covered by a Schedule 8 or 9 matter; witness for each uncovered one | C | L |
| C4 | Every concurrent matter has a priority rule that settles a conflict | C | L |
| F1a | Shares sum exactly to the pool, rounding included | F1 | L |
| F1b | Each share ≥ 0 and monotone in the pool | F1 | L |
| F1c | Ratios equal 70/15/15, 60/40 and 50/25/25 exactly, apart from the rounding remainder | F1 | L |
| F2a | tax(0) = 0, and tax ≥ 0 | F2 | L |
| F2b | Each stated fixed amount equals the sum of the lower bands at their rates | F2 | L |
| F2c | tax is non-decreasing in income, for every status and both years | F2 | O |
| F2d | No cliff: one more paisa of income never raises tax by more than the top marginal rate × 1 paisa | F2 | O |
| F2e | The first-band proviso lowers tax by exactly the 1% band amount for exempt taxpayers | F2 | L |
| F2f | The women's rebate applies only to resident women whose income is solely remuneration | F2 | L |
| F2g | The year-over-year difference FY 2083/84 − FY 2082/83, as a function of income and status | F2 | O |

Every proof first checks that its premises are satisfiable, so no result is vacuous.

Results are reported as one of:
- proved;
- refuted with a replayable witness;
- checked within a stated bound;
- timeout or unknown;
- not attempted, with the reason.

## 6. Case universe and seeded faults

### Cases (`experiments/method-pilot/cases/`)

- **C:** every (level, matter) pair (118 matters × 3 levels), every LGOA `s11` function, and 12
  synthetic laws: valid, ultra vires, concurrent with conflict, and concurrent without conflict.
- **F1:**
  - pools of 0, 1, 19, 20 and 21 paisa, a prime, Rs 10¹² and Rs 10¹² + 1 paisa;
  - royalty cases with one, two or three affected local levels.
- **F2:**
  - every band edge −1, 0 and +1 paisa;
  - incomes of 0, 1 paisa and Rs 10⁹;
  - statuses: individual, couple (FY 2082/83), first-band-exempt, woman with remuneration only,
    woman with mixed income;
  - plus 10,000 random incomes.

### Expected outcomes

- About 40 edge cases per fiscal slice and all C validity cases are **hand-computed from the
  reference interpretation**. They are signed off before any tool runs.
- The random cases have no oracle. They are used only for behavioural diffs between tools.
- No published official worked examples were fetched; that is a known gap.

### Seeded faults

Each fault is a source-level edit, re-encoded by the arm, so that the translation step is
exercised as well.

| Slice | Seeded faults |
|---|---|
| C | move a Schedule 5 item into Schedule 6; delete `art58`; drop the paramountcy rule; add an overlap edge between Schedules 5 and 6 |
| F1 | 70/15/16; remove `s6a`; drop the rounding remainder |
| F2 | 5 lakh → 50 lakh at one edge; 10% → 1% in one band; a fixed amount inconsistent with its band; the 1% applied to exempt taxpayers |

## 7. Arms

| Arm | C | F1 | F2 | Notes |
|---|---|---|---|---|
| Lean 4 | yes | yes | yes | default-calculus library for exceptions; `decide`/`omega`/`simp` first, manual proofs recorded |
| Z3 | yes | yes | yes | properties as satisfiability queries; replayable witnesses and unsat cores |
| clingo | yes | yes | attempt | report grounding size; if F2 blows up, retry with clingcon or s(CASP) once, then record it |
| Catala | — | yes | yes | readable reference and differential oracle on executions only |

**Encoders.**
- Each arm is built by an agent from the same packet: the pinned clause files, the reference
  interpretation, the cases and the property list. Every arm has the same time budget.
- To measure encoding variance, **a second independent encoder** builds the Z3 arm for slice C.
- **Amendment test:** arms are built on FY 2082/83 first. The FY 2083/84 text is released only
  after every arm freezes its FY 2082/83 encoding.

## 8. Measurements (`experiments/method-pilot/results/`)

| Dimension | Measure |
|---|---|
| Fidelity | correct, incorrect, indeterminate and unsupported on the expected cases |
| Properties | the result class for each property in §5 |
| Diagnostics | witness replayable (yes/no); core minimality (subset-minimal or not); lawyer-actionable rating 1–3 by the reviewer |
| Seeded faults | detected (yes/no), and by which property |
| Effort | hours per provision, lines excluding quoted law, manual proof steps, automation failures |
| Amendment | hours, lines changed, proofs broken and repaired |
| Deployment | browser bundle size, cold start, per-case latency, native/browser parity on all cases |
| Trusted base | every component the result relies on |
| Readability | the reviewer answers 10 questions per slice from each encoding; reported as indicative (N = 1–2) |

## 9. Decision rule (pre-registered)

### Eligibility for a slice

A tool is eligible for a slice only if all three hold:
- it gives no unexplained wrong answer on the expected cases;
- it detects at least 90% of the seeded faults relevant to that slice;
- if it claims a browser role, its browser build matches the native results on every case.

### What counts for and against each tool

| Tool | For | Against |
|---|---|---|
| **Lean 4** | All L-properties proved for both years, with no `sorry` and only the standard axioms (`propext`, `Quot.sound`, `Classical.choice`). The amendment re-proof costs ≤ 2× the cheapest other arm's re-encoding. A compiled calculator of ≤ 1 MB compressed matches native on every case. | More than half the L-properties need manual proofs longer than 30 lines. Or the amendment breaks more than half the proofs. Or it cannot express C's powers and defaults without distorting their meaning. |
| **Z3** | Every seeded fault found with a replayable witness. Every F property decided within 60 s. C defaults encoded without per-case hacks. | `unknown` or a timeout on F2 rounding or band properties. Or priority or default semantics that need a hand-written special case per provision. |
| **clingo** | Residual and default powers, overlaps and validity expressed directly. C1–C4 decided, with explanations through xclingo or clingo-explaid. | Grounding above 10⁷ atoms or 60 s on F1 or F2. That rules clingo out for that slice only, not overall. |
| **Catala** (reference) | Readable literate source, every F case passes, and the amendment is the cheapest. Any of these makes it a candidate source of record for F. | It is not scored on C. |

### Outcome

For each slice the outcome names a primary tool, its checkers, and the dropped tools. Each has a
paragraph of *why* and *why not* that cites the measurements. A tie goes to the smaller trusted
base, then to the lower amendment cost.

## 10. Threats to validity

- The encoders are agents, not lawyers, and there are only one or two human reviewers.
- Lean expertise differs from SMT/ASP expertise, so effort comparisons carry tooling bias.
- Much of the Law Commission text is garbled. The extracted text marked `text_quality = "garbled"`
  limits how directly a provision can be traced to its source.
- These are small, well-structured slices. Results may not carry over to open-textured provisions.

## 11. Layout

```
experiments/method-pilot/
  reference/   interpretation.md, matter ontology, sign-offs
  cases/       expected cases (signed off), random seeds, seeded faults
  lean/  z3/  clingo/  catala/   one arm each, with an effort log
  results/     per-arm results and the comparison table
```

Runs log to `runs/<run-id>/`.

## Prior from outside research

Recorded on 2026-12-16, after the Z3, second Z3 (slice C) and clingo arms had frozen and before the
Lean 4 and Catala arms reported. It is a reading of outside research, not a hypothesis of this pilot,
and it does not change the decision rule in section 9. The decision record says whether the pilot's
evidence agrees with it.

- For business and legal logic, Catala as the readable source with Z3 as its checker fits best.
- For algorithms and systems, Lean 4 fits best.

This section is not given to the arms.

## Amendments

1. **2026-12-16, reference correction (C3-breadth, narrow reading).** The reference said the narrow
   reading has 29 witnesses (reader C2-A's). The signed cases use 31: those 29 plus s11.2.h.19 and
   s11.4.k.3, which reader C2-B found uncovered under the broad reading, since a narrow reading cannot
   cover what the broad one leaves uncovered. The second Z3 encoder for slice C followed the reference
   as written and reported both functions as depending on the dispute. The reference now states the 31.
   No arm reruns; the scoring counts those two answers as a reference error, not an encoding error.
   Arms that start after this date get the corrected packet.
2. **2026-12-16, reading of the Lean "amendment breaks more than half the proofs" criterion (§9).**
   Chosen after the result was known. The FY 2083/84 amendment broke 30 of the 43 FY 2082/83 F2
   theorems (30 of 90 Lean theorems overall). No FY 2082/83 rule changed: the proof tactic could not
   see through the new per-year table lookup, and one added line in its unfold list repaired all 30.
   The criterion is read by **repair cost**, not by count, because its purpose is the cost of keeping
   proofs alive through amendments; read this way it is not triggered. The raw counts are reported
   beside the reading so that the count reading can be applied by anyone who prefers it. Decided by
   the reviewer: the alternative (count, triggered for F2) was considered and not taken.
