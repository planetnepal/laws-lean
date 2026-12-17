# laws-lean — plan

**Goal:** one public repo that evolves into a webapp for **LEAN**-verifying legal regulations.

The intent is not to certify the Constitution at first; it is to LEAN-verify the regulations, and later
see how those verifications apply to / against the Constitution.

---

## 1. What "LEAN" means here (the crux)

The encoding choice (standard vs dyadic deontic, which priorities, which exceptions) changes the result
on the *same* text. So the tool must make the encoding explicit, versioned and **comparable**:

- **One file per provision**, `.rule` (TOML-like header + rule body), plus a `corpus.lock` pinning the
  document version.
- **Two encodings** of the same corpus, generated from the same source: `deontic` and `dyadic`. The
  dashboard shows where they disagree — disagreement is a signal of ambiguity, not a bug in the tool.
- **Defeasible rules** with explicit priorities, each with a source span.
- Everything the LLM produced is marked `llm-suggested` and must pass a human sign-off to become `formal`.

## 2. Repo structure

```
laws-lean/
├── AGENTS.md                  # rules for agents working here
├── README.md
├── docs/
│   ├── PLAN.md                 # this plan
│   ├── ARCHITECTURE.md
│   ├── EVALUATION.md           # metrics, gold sets, seeded-fault suite
│   └── decisions/              # dated decision records
├── data/
│   ├── corpus/                 # the legal documents, as ingested text (public domain)
│   │   ├── np/                 # Nepal
│   │   │   ├── constitution/
│   │   │   ├── acts/
│   │   │   └── rules/
│   │   └── <jurisdiction>/
│   ├── versions/               # version pins, amendment notes, translation provenance
│   └── gold/                   # hand-built gold sets for evaluation
├── app/
│   ├── rulespec/               # the rule representation (schema, parser, validator)
│   ├── rulesolve/              # the solver backends (Z3, clingo, later Lean)
│   ├── translate/              # LLM translation plugin (quality first)
│   ├── classify/               # provision classification
│   └── report/                 # static report generator (HTML + JSON)
├── reports/
│   ├── published/              # generated static reports, one folder per run
│   └── templates/              # report templates
├── runs/
│   └── <run-id>/               # one folder per run: inputs, outputs, logs, evaluation
├── tests/
│   ├── seeded-faults/          # mutation testing: known contradictions, removed exceptions
│   └── gold/                   # precision/recall evaluation
├── tools/
│   ├── laws                  # CLI entry point
│   ├── ingest.py
│   ├── classify.py
│   ├── encode.py
│   ├── run.py
│   └── report.py
└── .beads/                    # Beads task tracker (git-ignored, stealth on public repo)
```

**Why this layout:** the six views a user walks through (Corpus → Provisions → Classify → Encode → Run →
Report) map one-to-one to folders, so a reader can trace any finding to the verbatim clause, the formal
rule, the witness, and the strongest counter-argument without reading the code.

## 3. Product: what the webapp does

### 3.1 Three kinds of report

1. **Paper** — the approach we took, with outcomes and next steps. A static PDF/HTML generated from
   `docs/` and `runs/`, suitable for publication.
2. **Verification & inconsistencies** — the crux. Every finding links to the verbatim clause, the formal
   rule, the minimal unsat core / counterexample / conflict witness, the strongest counter-argument, a
   confidence rating, and a status of `formal` / `heuristic` / `llm-suggested`.
3. **Dynamic HTML app** — no server-side component. A static site that lets users click through
   provisions, see the rule, run a check in the browser (WASM solver), and read the report.

### 3.2 Six views

1. **Corpus** — the documents ingested, each with version, source URL, effective dates, translation
   provenance, and an "amended to" note.
2. **Provisions** — every article/clause with stable IDs, a reference graph, cross-reference cycles and
   dangling references flagged.
3. **Classify** — each provision typed (competence, procedure, deadline, definition, exception,
   open-textured right) with the rule of the type and the confidence of the classifier.
4. **Encode** — the machine-readable rule for each provision, side by side with the source span.
5. **Run** — pick a question, a scope, or "the whole corpus"; the engine runs and streams a log.
6. **Report** — the published verification report, with the evaluation trend per provision and per release.

## 4. Architecture

### 4.1 `rulespec` — a language for rules, not a DSL you invent per project

- **One file per provision**, `.rule` (TOML-like header + rule body), plus a `corpus.lock`.
- **Two encodings** of the same corpus, generated from the same source: `deontic` and `dyadic`.
- **Defeasible rules** with explicit priorities, each with a source span.
- Everything the LLM produced is marked `llm-suggested` and must pass a human sign-off to become `formal`.

### 4.2 `rulesolve` — Lean primary, with checkers (decided by the method pilot)

Decision: `docs/decisions/2026-12-16-method-pilot-decision.md`. The pilot encoded the same signed
slices in four tools; all four answered every case identically, so the roles rest on proofs, cost and
readability.

| Tool | Role | Why |
|---|---|---|
| **Lean 4** | **primary** for competence (C) and fiscal rules (F1, F2) | proved nearly every property for every input, cheapest amendment, small native calculator, smallest trusted base |
| **Catala** | readable twin for fiscal rules | the version a lawyer reads, with each Nepali clause beside its code; must agree with Lean on every case and every random income |
| **Z3** (`z3-solver`) | checker for fiscal rules | fast decisions with replayable counterexamples; a per-input totality check is standard, so no property holds vacuously |
| **clingo** | checker for competence rules | states defaults, residual powers and overlaps most directly, with explanations |

Dropped: Z3 for competence (closure axioms; two encoders diverged), clingo for fiscal rules (32-bit
arithmetic). Lean's own default calculus represents exceptions and gaps. Browser builds and the
readability check are follow-ups.

### 4.3 Translation: LLM drafting → solver check → human review, never zero-shot

- Segment → classify → propose rules → **every rule keeps its source span** → solver re-checks the rule
  against the source (does the rule entail the clause and is it entailed by it?) → human lawyer validates
  a sample → metrics on the gold set.
- The pipeline is a **plugin** (`translate/`) so the LLM can be swapped. **Quality first:** drafts come
  from the models that score best on the signed rules (`experiments/model-bakeoff/results.md`). By
  default two independent cloud readers draft each clause (`agy:gemini-4-neon-low` and
  `agy:claude-sonnet-5-5-low`); facts they agree on become the draft, facts only one found are queued for
  review. Each draft records the models and versions. Local models stay pluggable and are re-measured as
  they improve.

## 5. Corpus and legal scope (Nepal)

- **Primary sources:** the official Nepali text (Nepal Law Commission, `lawcommission.gov.np`) and the
  Constitute Project translation; note that multiple English translations exist and differ.
- **Phase 0 scope (the pilot):** Article 57 and Schedules 5–9 (federal/provincial/local competence),
  Article 134 (emergency), Article 136 (amendment), plus 2–3 subordinate acts.
- **Rights clauses** are treated as argument nodes (mapping counter-arguments), never "verified".
- **Nepali-English translation review** is a human gate, not an LLM step, until a lawyer signs off.

## 6. Evaluation: the part that makes the tool honest

- **Seeded faults** (mutation testing): inject known contradictions, remove an exception, swap two
  priorities, create a circular reference; the tool must find them. Report recall with denominators.
- **Lawyer precision rating**: a sample of findings is rated; precision is reported per document and per
  class.
- **Divergence across two independent encodings** (deontic vs dyadic) is shown as a finding, not hidden.
- **No public benchmark exists** for false-positive rates across whole constitutions plus subordinate
  regulations; the pilot generates its own.

## 7. Phases

| Phase | Scope | Exit gate |
|---|---|---|
| **0. Foundations** | `rulespec` schema, `rulesolve` CLI with Lean 4 primary and Catala, Z3 and clingo checkers (§4.2), `laws` CLI, static report generator, seeded-fault suite for one chapter | One chapter encoded, run and reported end-to-end; seeded-fault recall ≥ 90% |
| **1. Translation loop** | LLM translation plugin (quality first), source-span re-check, gold set, human sign-off flow | Extraction precision/recall measured; every `llm-suggested` rule promoted or dismissed |
| **2. Argument mapping** | counter-argument generation, attack/defense pairs, divergence view | A reader can trace any finding to the verbatim clause, the rule, the witness, and the counter-argument |
| **3. Corpus scale** | the whole Constitution + subordinate acts, versioning, `corpus.lock`, amendment tracking | Full corpus encoded; two independent formalisations compared |
| **4. Public report** | the published dashboard, per-release evaluation trend | A fresh session can read the report without the repo |
| **5. Other jurisdictions** | India, Bhutan, Bangladesh, etc., same engine, new corpus | Second corpus runs through the same pipeline with no code change |

## 8. Task tracking

Beads (`bd` 1.4.0 on Dolt) as the task tracker, initialised with `--stealth --skip-hooks` so no
attribution trailers ever appear in a public repo. The six phase epics are seeded as beads and chained
in order.

## 9. Open decisions

1. ~~**Solver backend order**~~ — decided 2026-12-16 by the method pilot: Lean 4 primary, checkers per §4.2.
2. ~~**LLM translation**~~ — decided 2026-12-17: quality first, so cloud models draft; local models scored
   6–67% precision on the fiscal facts in the bake-off, and 15 of 57 clauses exact against 38–45 for the
   leading cloud models (`experiments/model-bakeoff/results.md`). Two independent readers by default
   (laws-lean-a8h.4). The input is public law, so local-only brings no privacy gain here.
3. **Public repo layout** — `data/ docs/ app/ reports/ runs/` as above.
