# laws-lean

A public, evolving webapp for **LEAN**-verifying legal regulations.

The intent is not to certify the Constitution at first; it is to LEAN-verify the regulations, and later
see how those verifications apply to / against the Constitution.

## What "LEAN" means here

The research concluded the encoding choice (standard vs dyadic deontic, which priorities, which exceptions)
changes the result on the *same* text. So the tool must make the encoding explicit, versioned and
**comparable**:

- **One file per provision**, `.rule` (TOML-like header + rule body), plus a `corpus.lock` pinning the
  document version.
- **Two encodings** of the same corpus, generated from the same source: `deontic` and `dyadic`. The
  dashboard shows where they disagree — disagreement is a signal of ambiguity, not a bug in the tool.
- **Defeasible rules** with explicit priorities, each with a source span.
- Everything the LLM produced is marked `llm-suggested` and must pass a human sign-off to become `formal`.

## Repo structure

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
│   ├── translate/              # LLM drafting: two independent readers, disagreements queued for review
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

## Development

Python 3.11+ and `pytest` for tests. The pilot consistency check and its tests also require
the `z3` executable on `PATH`.

```sh
python3 -m venv .venv && .venv/bin/pip install pytest
.venv/bin/python -m pytest
.venv/bin/python -m app.rulespec validate tests/seeded-faults/np-art57-sch5
.venv/bin/python -m app.rulespec conflicts tests/seeded-faults/np-art57-sch5
.venv/bin/python -m app.rulesolve
```

The raw source documents are not in the repository (see
[the hosting decision](docs/decisions/2026-12-15-raw-corpus-hosting.md)). Rebuild and check them from
the public register in `data/versions/sources.d/`:

```sh
python3 tools/corpus.py fetch     # download by URL, keep only files whose sha256 matches
python3 tools/corpus.py verify    # exit 2 if any registered file is missing or differs
```

The `.rule` format is specified in [`app/rulespec/SCHEMA.md`](app/rulespec/SCHEMA.md).

The Z3 command regenerates the [static pilot report](reports/published/pilot.html).
It checks unconditional facts and positive, equal-priority norms. Each grounded rule is a
named assertion, including the Schedule 5 facts that activate the Article 57 norms.
Exit 2 means Z3 found an inconsistent encoding and wrote its core (expected for the seeded
fixture). Exit 0 means consistent and exit 1 indicates an error.

## The `laws` command

`tools/laws` runs the Phase 0 chapter end to end, one command per view (`app/laws.py`):

```sh
tools/laws all          # verify the corpus, check the encodings, run Lean, Z3 and clingo, write the report
tools/laws corpus --verify [--amendments] | provisions | classify | encode [--draft SLICE | --dyadic] | run | argue | report
```

`run` and `all` log to `runs/<run-id>/laws.log` (not committed). `report` writes a static site to
`reports/published/<run-id>/`: `index.html` lists every finding with its witness, the rules and readings
it rests on (each linked), its strongest counter-argument, label, status (`formal` / `heuristic` /
`llm-suggested`), confidence and which checkers report it; `arguments.html` maps attack/defense pairs
for every finding, open-textured rights argument nodes (never verified), and `deontic` vs `dyadic`
encoding and reading divergences (`arguments.json`); `rules.html` shows every rule beside the clause
extract it quotes, linked to the `.rule` file and the official source; `corpus.html` the documents and
the reference graph; `run.html` what each checker did. Every finding is a hypothesis for legal review,
not a legal conclusion.

Catala is the readable twin of the fiscal rules (F1 and F2): `app/rulesolve/catala/` holds each pinned
Nepali clause beside its English gloss and code. `python -m app.rulesolve catala` checks that Lean and
Catala give the same answer on every signed fiscal case and on 10,000 random incomes × 8 statuses in both
fiscal years (`tests/test_catala_agreement.py` fails on any difference). It needs Catala 1.3 (opam switch
`catala`); clerk builds inside `app/rulesolve/catala/`.

## Drafting rules with an LLM

`python -m app.translate draft --slice f1 --clause s7.2` asks a model (default Claude Opus via the
Claude Code CLI; also `--backend codex|agy|grok|pi`, `--model`, `--effort`) to draft the clause as
facts in the slice's vocabulary (`app/translate/vocab.toml`), with signed rules of the same slice as
examples and the clauses it refers to as context. Every fact must quote the clause verbatim; facts
whose quote is not in the text, or that fall outside the vocabulary, are rejected and listed. The
draft is a `.rule` file with status `llm-suggested` that passes the validator; it becomes `formal`
only when a person signs it off.

`python -m app.translate dual --slice f1 --clause s7.2` drafts with two independent readers
(default `agy:gemini-4-neon-low` + `agy:claude-sonnet-5-5-low`), writing agreed facts as active
rules, commenting reader-only facts for review, and emitting `queue.json` and `queue.md`. Human
sign-off and audit commands:

```sh
python -m app.translate queue                                        # count statuses and list llm-suggested rules
python -m app.translate promote DRAFT.rule --by NAME --note NOTE     # verify corpus span -> status = formal
python -m app.translate dismiss DRAFT.rule --by NAME --reason WHY    # record dismissal -> status = dismissed
```

`python -m app.translate eval [--workers N] [--resume]` redrafts every signed clause (never showing
it as an example) and reports precision and recall against the signed facts. Output goes to
`runs/translate-*/`, which is gitignored because drafts quote clause text.

## Three kinds of report

1. **Paper** — the approach we took, with outcomes and next steps.
2. **Verification & inconsistencies** — the crux. Every finding links to the verbatim clause, the formal
   rule, the minimal unsat core / counterexample / conflict witness, the strongest counter-argument, a
   confidence rating, and a status of `formal` / `heuristic` / `llm-suggested`.
3. **Dynamic HTML app** — no server-side component. A static site that lets users click through
   provisions, see the rule, run a check in the browser (WASM solver), and read the report.

## Six views

1. **Corpus** — the documents ingested, each with version, source URL, effective dates, translation
   provenance, and an "amended to" note.
2. **Provisions** — every article/clause with stable IDs, a reference graph, cross-reference cycles and
   dangling references flagged.
3. **Classify** — each provision typed with the rule of the type and the confidence of the classifier.
4. **Encode** — the machine-readable rule for each provision, side by side with the source span.
5. **Run** — pick a question, a scope, or "the whole corpus"; the engine runs and streams a log.
6. **Report** — the published verification report, with the evaluation trend per provision and per release.

## Rules

- No agent attribution anywhere: no `Co-Authored-By`, "Generated with" or similar lines in commits,
  pull requests, documents or code.
- Look before you act: read the diff, list the files, run the dry run.
- Ask before pushing, changing GitHub settings, or touching files outside this repo.
