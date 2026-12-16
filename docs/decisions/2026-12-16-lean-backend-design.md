# Design: the Lean 4 backend and how `.rule` files feed it

- **Date:** 2026-12-16
- **Status:** accepted on 2026-12-16 (option B).
- **Task:** `laws-lean-dh0.9`.
- **Context:** `docs/decisions/2026-12-16-method-pilot-decision.md` makes Lean 4 the primary encoding
  for slices C, F1 and F2. The pilot's Lean arm (`experiments/method-pilot/lean/amend-fy2083-84/`)
  was written by hand from the reference interpretation and never touched `.rule` files
  (`app/rulespec/SCHEMA.md`). This note settles how the two fit together.

## 1. The question

`.rule` files are where a provision gets its source span, its status (`llm-suggested`, `draft`,
`formal`, `dismissed`), its sign-off and its deontic/dyadic pair. The translation loop of Phase 1
writes `.rule` files. Lean is where the logic runs and the proofs live. What goes from one to the
other, and what stays hand-written?

What the pilot showed:
- The **data** of the law is large and mechanical: 118 schedule items and their ontology edges,
  297 LGOA functions and their coverage, tax bands, fixed amounts and sharing ratios. In the pilot
  the C data was already generated (`gen/gen_c_data.py`, 384 lines of Lean), and the amendment
  changed mainly F2 data.
- The **logic** is small and needs judgement: the default calculus (66 lines), the competence model,
  the rounding rules, the tax function, and the proofs. The amendment broke proofs only through the
  shape of the data lookup, and one line fixed them.
- `.rule` bodies are Horn rules with norms. They express facts and simple rules well, but not
  integer arithmetic over bands, and nothing in them can carry a proof.

## 2. Options

**A. Lean as a compiler target.** Every `.rule` body is translated into Lean, rules included, and
proofs are written over the generated code.
- For: one source of truth.
- Against: `.rule` cannot express the arithmetic, so the schema would have to grow into a
  programming language. Proofs over generated code break whenever the generator changes. This is the
  most work, and the pilot gives no evidence for it.

**B. Data from `.rule`, logic in Lean, linked by clause ID (recommended).**
- The law's **data** is written as `.rule` facts, for example
  `then listed(schedule5, central_police)` (already the pilot fixture's style), or
  `then band(fy2082_83, individual, a, 0, 50000000, 1, 100)`. A generator turns signed facts into
  Lean data modules, as `gen_c_data.py` does now.
- The **logic** stays hand-written Lean: the default calculus, the models and the proofs. Every Lean
  rule cites the `.rule` id it implements, in a doc attribute that a test can read.
- A **link check** runs in the test suite: every `.rule` that is `formal` has Lean code citing it,
  and every Lean citation names an existing rule. A Lean result is `formal` only when every rule it
  rests on is `formal`; otherwise it carries the weakest status, so an unsigned rule can never
  produce a `formal` finding.
- Pending disputes stay as switchable readings in Lean, named as in the reference interpretation.
- For: it is what the pilot built and measured. Amendments become data edits plus, at most, a
  lookup change. `.rule` keeps its job for sources, status and sign-off, and the Phase 1 translation
  loop still writes `.rule` facts.
- Against: two representations must be kept linked. The link check is what keeps them honest.

**C. Lean only, without `.rule`.**
- For: least machinery.
- Against: it loses source spans, statuses, sign-off and the deontic/dyadic comparison, and leaves
  the Phase 1 translation loop with nothing to write.

## 3. Proposal (option B)

1. **Layout.** `app/rulesolve/lean/` is a Lake project pinned to the installed toolchain, core
   library only, as in the pilot:
   - `LawsLean/Default.lean`: the default calculus;
   - `LawsLean/{C,F1,F2}/Model.lean`: hand-written logic, each definition citing its rule ids;
   - `LawsLean/{C,F1,F2}/Data.lean`: **generated**, never edited by hand;
   - `LawsLean/{C,F1,F2}/Props.lean`: the protocol properties as theorems;
   - `Main.lean`: the executable.
2. **Rules.** `data/rules/np/<slice>/*.rule` hold the facts, one file per provision, with source
   spans into the corpus clause IDs. The first set is generated once from the signed reference
   (`matters.json`, `interpretation.md`, `signoffs.toml`), with status `formal` where the reference
   is signed and `draft` where a dispute is pending. After that the `.rule` files are the source.
3. **Generator.** `app/rulesolve/lean_gen.py` turns `.rule` facts into the `Data.lean` modules. It is
   deterministic, and `--check` says whether the generated files are current.
4. **Interface.** The executable reads cases as JSON lines and writes answers as JSON lines, in the
   format of the signed cases. `python -m app.rulesolve lean` builds the project, runs the cases,
   runs the axiom check, and writes a JSON summary of properties (theorem name, status, axioms) for
   the report.
5. **Tests.**
   - `lake build` with no `sorry`, and only `propext`, `Quot.sound` and `Classical.choice`;
   - every signed case for C, F1 and F2, both fiscal years;
   - the link check, and the generator's `--check`;
   - the pilot's 11 seeded faults rerun against the backend, kept for `laws-lean-dh0.6`.
6. **Order of work.**
   1. Move the Lean code and make it build and pass the cases from the repo.
   2. Write the generator and the first `.rule` data set, and check that the generated `Data.lean`
      equals the pilot's.
   3. Add the link check and status propagation.
   4. Add the CLI and JSON interface.

   Each step is committed and pushed when its tests pass.

## 4. Open points

- **Encoding of norms.** Competence is "the federation may legislate on X", a `P(...)` norm in
  deontic form, while the pilot's Lean uses a `power level item` relation. The link check maps one
  to the other. Running the deontic/dyadic comparison on these files is kept, but only as a check on
  the `.rule` side.
- **Toolchain pin.** Lean 4.37.0 is installed on the three work machines by dotsetup. A version
  change is a dotsetup change first.
- **What the status covers (step 3, 2026-12-16).** The link check reads the `rules:` lines that
  `lean_gen.py` writes into each generated definition's doc comment, and `Deps.lean` lists the
  definitions each theorem rests on. So a theorem's status is the weakest status of the *data* it
  uses. Provisions that live only in hand-written logic (the provisos, the women's rebate, the
  default calculus) have no `.rule` files yet and so cite none; they get them from the Phase 1
  translation loop, and from then on the same check covers them.
- **Interface (step 4, 2026-12-16).** `python -m app.rulesolve lean` takes and gives JSON lines as
  section 3.4 says, but the Lean executable itself still reads tab-separated lines: the Python side
  converts. The C-law cases state the other law in prose, and that keyword translation is simpler and
  easier to test in Python than in Lean.
