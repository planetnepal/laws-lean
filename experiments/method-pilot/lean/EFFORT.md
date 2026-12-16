# EFFORT — Lean 4 arm

Started: 2026-12-16T15:07:22Z (budget 6 h, ends 2026-12-16T21:07Z)

## Log

- 15:07Z start; reading BRIEF.md
- 2026-12-16T15:11:18Z read BRIEF, protocol, interpretation (all sections), cases, faults, matters.json structure. Plan: Lake project, core only; scaled-integer arithmetic (milli-paisa) so omega can prove F properties; a small Catala-style default calculus for exceptions; Python glue only to turn packet JSON into Lean data/inputs and to assemble answers.
- 2026-12-16T15:13:48Z F2 model written (LawsLean/F2/Model.lean); evals match hand values; first omega proof of monotonicity closed by simp+split+omega in ~1 s.
- 2026-12-16T15:15:21Z F2 properties done (LawsLean/F2/Props.lean): F2a, F2b, F2c, F2d, F2e proved for all incomes by one macro (simp unfold + split + omega), ~9 s wall for the file. F2f: one manual proof, 4 lines (unfold; cases; simp_all) — under 30 lines. Refutations with decide-checked witnesses for alternative readings (literal-cliff, employment-only stated-carry, whole-d-band, tiers-exclusive). Starting F1.
- 2026-12-16T15:18:45Z F1 model + properties done. F1a/F1c(LR, HK two-way)/F1b proved for all pools via simp+split+omega macro. Automation note: the two 3-way monotonicity proofs (F1b for 70/15/15 and 50/25/25) hit the default heartbeat limit (200k) — raised to 4M, they then close (~25 s each); no manual proof. Royalty unit splits with external weights: generic largest-remainder over lists not proved; checked within a bound (pools 0..400 × 7 weight vectors) by decide +kernel. Starting C data generator.
- 2026-12-16T15:21:47Z C data generator (gen/gen_c_data.py), model (LawsLean/C/Model.lean) and properties (C/Props.lean) done. All C properties by decide +kernel over the finite data (~10 s). One manual proof: c1_all (lifting the finite check to a statement over subjects), 6 lines. C2 refuted, 95 witness edges (matches the ontology's own 95 C2-impact edges, an independent cross-check); C3 refuted, 31 narrow / 23 broad; C4 proved. Automation failures: `decide` on leafNames.size hit maxRecDepth -> switched to decide +kernel; first guesses of witness counts were wrong and decide reported them false (fixed numbers from the evaluated lists, not from cases).
- 2026-12-16T15:23:36Z executable (Main.lean) + glue (gen/run_cases.py) running: first run 928/956 match, all 28 mismatches were the order of a set-valued field (overlapping items printed in numeric order, packet uses string order); switched the printing order (formatting only, not the encoding).
- 2026-12-16T15:25:44Z results: 956/956 entries match (52 unsettled matched as unsettled); properties.toml, mismatches.md written; axioms checked (90 theorems, only propext/Quot.sound/Classical.choice). Executable 2.77 MB (gzip -9: 730 KB; stripped+gzip: 603 KB), cold start ~5 ms, 956 cases in 0.25 s, 80,000 random rows in 0.33 s.

## Phase 1 summary (written at freeze)

### Time per provision group (wall clock, UTC)
- Reading the packet: 15:07-15:11.
- F2 (Schedule 1 §1, bands, proviso, surcharge, rebate): model + properties 15:11-15:16.
- F1 (s5.2, s6, s6A, s7 + Schedule 4, vehicle proviso, royalty units): 15:16-15:19.
- C (art57, art58, Schedules 5-9, ontology, LGOA s11): generator + model + properties 15:19-15:22.
- Executable, glue, case run, results files: 15:22-15:26.

### Lines written (no quoted law in any file)
| File | Lines |
|---|---|
| LawsLean/Default.lean (default calculus) | 66 |
| LawsLean/C/Base.lean | 40 |
| LawsLean/C/Model.lean | 223 |
| LawsLean/C/Props.lean | 84 |
| LawsLean/C/Data.lean (generated) | 384 |
| LawsLean/F1/Model.lean | 145 |
| LawsLean/F1/Props.lean | 110 |
| LawsLean/F2/Model.lean | 237 |
| LawsLean/F2/Props.lean | 155 |
| Main.lean (executable) | 262 |
| gen/gen_c_data.py, gen/run_cases.py (glue, Python) | 101 + 134 |
Hand-written Lean: ~1,320 lines; generated data: 384.

### Manual proofs (steps decide / omega / simp did not close by themselves)
| Theorem | Lines | Note |
|---|---|---|
| LawsLean.C.c1_all | 6 | rcases + use of the decided finite check |
| LawsLean.F2.f2f_only_eligible | 4 | unfold; cases on two Bools; simp_all |
No property needed a manual proof longer than 30 lines. All F1 and F2 arithmetic properties close
with one macro each: `simp [definitions]; repeat' split; omega` (F1 adds a `simp only
[List.length_*]` after the split). All C properties close with `decide +kernel`.

### Automation failures and what was done
- `omega` first failed on F2 monotonicity because the surcharge rates `s1`/`s2` were not unfolded: added them to the simp set.
- F1 three-way monotonicity (70/15/15 and 50/25/25 largest remainder) exceeded the default 200,000 heartbeats (`whnf` timeout): raised to 4,000,000 for those two theorems; they then close in about 25 s each. F1/Props.lean builds in 65 s in all.
- The first F1 macro failed with "simp made no progress" on goals with no list lengths left: wrapped that step in `try`.
- `decide` on `leafNames.size = 297` hit maxRecDepth: used `decide +kernel`.
- Wrong guessed witness counts (C2 74, by-kind/by-confidence) were rejected by `decide` with "proved the proposition is false"; replaced by the evaluated counts (95 etc.), cross-checked against the ontology's own C2 tags.
- Lean 4.37's String API (`drop` returns a slice, no `trim`) broke the first Main.lean build: used `replace`, `trimAscii`, `trimAsciiEnd`.
No `sorry`, no `native_decide` (which would add `Lean.ofReduceBool`).

### Trusted base
- Lean 4.37.0 kernel (all theorems); the elaborator, `omega`, `simp`, `decide +kernel` only produce terms the kernel re-checks.
- Lean core library (Init): Int/Nat arithmetic, List, Array, String. No Mathlib, Batteries or other Lake package.
- Axioms: propext, Quot.sound, Classical.choice (results/axioms.txt).
- Lean compiler + C toolchain for the executable (the proofs are about the same Lean definitions the executable runs; the compiled code is not itself verified).
- Glue (not verified): gen/gen_c_data.py (transcribes matters.json and interpretation.md §3 into Lean data), gen/run_cases.py (case JSON to input lines, prose other_law to structure, answer assembly and comparison). The data transcription is the largest unverified step: C3 in particular is a check of curated data.

### Default-calculus representation (exceptions, residual, provisos)
`LawsLean/Default.lean`: a term is a leaf of rules (each: source clause ID, applies?, value) or
`exc hi lo`, where the exceptions in `hi` override `lo`. Evaluation: if no rule in `hi` fires,
`lo` decides; rules that fire at the same level must agree, otherwise the result is `conflict`
(reported as "no rule settles the conflict", never resolved silently); nothing firing is `none`.
Uses: art58 residual as the default under the listings (`C.powerTerm`); art57(6)/(7) paramountcy as
exceptions over "each exclusive grant favours its holder", so two exclusive grants on one subject
give `conflict` = the C-excl-excl gap, and general paramountcy (alternative) is a further exception
layer (`C.conflictTerm`); the band-(a) proviso over band (a) (`F2.clauseA`); the §1(11) women's
rebate over the band tax (`F2.finalTax`); the s5(1)(a) tanga/rickshaw proviso over s6A sharing
(`F1.vehicleTax`). The calculus is executable and decidable, so `decide`/`simp` see through it.

### Missing at freeze
- F2g (needs FY 2083/84).
- Royalty unit splits among affected units (external weights): properties checked within a bound (pools 0..400, 7 weight vectors), not proved for all weights.
- C-residual alternatives R2/R3 and art57.4 federal-overlay are not encoded (both signed out, not cases).
- F2-1pct alternatives band-removed and conjunctive-funds are not encoded (signed out; the cases have no fund-level input).
- Couple-one-exempt apportionment is a gap: reported as a range, no property proved for it.
- No browser build.
- 2026-12-16T15:26:16Z FROZEN written (phase 1 encoding frozen).
- 2026-12-16T15:27:49Z phase 2 started: gen/faults.py copies the frozen encoding to faults/<id>/, applies the re-encoding, rebuilds every property and reruns every case.
- 2026-12-16T15:35:37Z phase 2 done (runs/faults-20261216T152749Z.log, 15:27:49-15:32:30, 4 faults in parallel; each copy rebuilds the library from scratch in 70-180 s). 11/11 faults detected; 9 by a property, 2 (C-fault-1, F1-fault-2) only by cases. results/faults.toml written.
  Automation notes from phase 2: in F1-fault-1 two F1 theorems ended in heartbeat timeouts after omega found no proof (the fault makes them false); in F1-fault-3 the re-encoding's `if` on the split stopped the simp/omega script for F1b, a false alarm (floor-all is monotone) — recorded as such.

## Final notes

### Hours used
Start 15:07:22Z, phase 1 frozen 15:26:16Z, phase 2 done 2026-12-16T15:35:37Z: about 0.45 h of the 6 h budget.

### Hardest things to express in Lean (no Mathlib)
1. Open-textured coverage (C3) and the matter ontology: Lean can only check curated data (which LGOA
   function falls under which item) for consistency; the legal judgement lives in the data, which
   is transcribed by unverified glue.
2. Defaults, exceptions and gaps: Lean has no built-in notion of defeasible rules, so a small
   default calculus had to be written (and kept decidable so that decide/simp see through it).
   Distinguishing "no rule" (gap) from "conflicting rules" and from "unsettled reading" needed three
   separate outcome classes.
3. Pending readings and unsettled answers: every pending dispute had to become an enumerated
   parameter and every case answer a set of values over the open choices (min/max reported), so
   that the same function both answers the cases and carries the proofs.
Smaller: largest-remainder rounding over arbitrary unit weights (generic list reasoning) was not
proved, only bounded-checked; Lean 4.37's changed String API cost a rebuild.

### Missing libraries (finding)
- Mathlib/Batteries would have given `linarith`, `split_ifs`, `Finset.sum` lemmas and `Rat` field
  tactics. They were not needed for F1/F2 because exact milli-paisa integers keep everything inside
  `omega`. They would have made a real difference only for the generic largest-remainder proof
  over a list of external weights (sums over permutations), which was left as a bounded check.
- 2026-12-16T15:35:45Z removed the fault copies' .lake build caches (368 MB, regenerable with lake build); reports and build logs kept.

## AMENDMENT (FY 2083/84)

- 2026-12-16T16:26:38Z AMENDMENT start; reading AMENDMENT.md, protocol §8, interpretation F2 (fy2083-84).
- 2026-12-16T16:27:58Z copied frozen sources (Axioms.lean, gen/, lake files, LawsLean/, LawsLean.lean, lean-toolchain, Main.lean) to amend-fy2083-84/; baseline build of the unchanged copy started.
- 2026-12-16T16:28:35Z F2/Model.lean amended: Sched gains tier2/e-rates/fy-prefix fields, new sched8384 table, Sched.forYear, FY type; s1/s2 now read the table; taxM has the one-tier (e) branch; clause IDs carry the year; Status.tp/tax take fy (default FY 2082/83). Props.lean unchanged: building it to count broken proofs.
- 2026-12-16T16:30:49Z unchanged F2/Props.lean against the amended model: 30 of 43 F2 theorems broke (all f2a_nonneg_*, f2c_*, f2d_* over all incomes, f2e_*, f2d_indivOther_employmentOnly_produced; 615 omega failures, logs runs/build-f2-unrepaired*.log). Cause: the f2auto simp set did not unfold the new Sched.forYear lookup, so omega saw the table fields as opaque. The 13 decide/rfl/manual theorems (f2a_zero, f2b_*, bands_ordered, refutation witnesses, f2f_*) still held. C and F1 untouched and rebuilt fine. Repair: add Sched.forYear, sched8384 to the f2auto simp set.
- 2026-12-16T16:32:37Z 30/30 broken F2 theorems repaired by the one-line simp-set change (no proof edited). New LawsLean/F2/PropsFY8384.lean: F2a-F2f for FY 2083/84 + F2g, all closed (f2auto), first try; one manual proof f2g_never_more (case split over statuses reusing the per-status lemmas). Main.lean and gen/run_cases.py: year field, --amend mode.
- 2026-12-16T16:33:53Z cases: FY 2083/84 194/194 match (38 unsettled matched), FY 2082/83 F2 230/230, C+F1 726/726 unchanged; random.tsv 80,000 rows FY 2083/84. properties.toml, amendment.toml, mismatches.md written. Amendment done; freezing.
- 2026-12-16T16:34:01Z amend-fy2083-84/FROZEN written; frozen phase-1 files verified unchanged against lean/FROZEN.
