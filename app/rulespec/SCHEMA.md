# `.rule` schema — `laws-lean/rule@0` (Phase 0)

One file per provision. A file has a TOML header between `+++` fences and a body of one or more
labelled rules. The parser is [`parser.py`](parser.py), the validator [`validate.py`](validate.py),
the deontic/dyadic pair [`encoding.py`](encoding.py), and a small reference evaluator used as a test
oracle [`evaluate.py`](evaluate.py). The solver backends live in `app/rulesolve/`.

```text
+++
schema   = "laws-lean/rule@0"
id       = "np.constitution.art57.1"     # dotted, lowercase; unique per encoding
title    = "Article 57(1): powers of the Federation"
encoding = "deontic"                     # deontic | dyadic
status   = "draft"                       # llm-suggested | draft | formal | dismissed
priority = 100                           # integer 0..1000, higher prevails in a conflict
kind     = "competence"                  # optional classification

[source]
corpus      = "np"
document    = "constitution"
version     = "2015-09-20"               # dated corpus version (YYYY-MM-DD)
clause      = "art57.1"                  # stable clause ID from the corpus ingest
span        = [0, 171]                   # character offsets [start, end) in the clause text
text        = "The powers of the Federation shall be vested in ..."
language    = "en"
translation = "Constitute Project English translation"
verified    = false                      # true once checked against the official text

[provenance]
author = "human"                         # human | llm (llm requires `model`)
+++

rule art57_1_federal_power
  if listed(schedule5, X)
  then P(federation, legislate(X))
```

## Header

| Key | Required | Rule |
|---|---|---|
| `schema` | yes | exactly `laws-lean/rule@0` |
| `id` | yes | `^[a-z][a-z0-9]*(\.[a-z0-9][a-z0-9_-]*)+$`; one id per encoding in a corpus |
| `encoding` | yes | `deontic` or `dyadic` |
| `status` | yes | see status rules below |
| `priority` | yes | integer `0..1000` (booleans and floats rejected); default for every rule in the file |
| `kind` | no | `competence`, `procedure`, `deadline`, `definition`, `exception`, `open-textured-right` |
| `title`, `notes` | no | strings |
| `derived_from` | no | set by `to_dyadic`: `<id>@deontic` |
| `[source]` | yes | `corpus`, `document`, `version`, `clause`, `span`, `text` required; `language`, `translation`, `verified` optional |
| `[provenance]` | no | `author` (`human`/`llm`), `model`, `prompt`, `date` |
| `[signoff]` | no | `by`, `date` (YYYY-MM-DD), `note` |

Unknown keys are errors, so typos never pass silently. `span` must be two integers with
`0 <= start < end`, and `end - start` must equal the length of `text`.

### Status rules

- `llm-suggested` — anything an LLM produced. Requires `provenance.author = "llm"` and a `model`.
  LLM output cannot be `draft`; it stays `llm-suggested` until signed off.
- `draft` — human-encoded, not yet reviewed.
- `formal` — requires a `[signoff]` and `source.verified = true`.
- `dismissed` — kept for the record; reviewed and rejected.

## Body

```text
rule <label>                  # lowercase label, unique per encoding across the corpus
  priority <int>              # optional, overrides the header priority
  if <atom>, <atom>           # optional, may repeat; all conditions must hold
  then <head>                 # exactly one
  unless <label>, <label>     # optional: the rule yields when any named rule fires
```

- **Terms:** `Var` (starts uppercase or `_`), `constant`, integer, or `functor(term, ...)`.
- **Atoms:** `pred(term, ...)`, optionally `not pred(...)` in conditions.
- **Heads:** a plain atom (a derived fact) or a norm `O|P|F(agent, action)` — obligatory,
  permitted, forbidden. In the dyadic encoding a conditional norm is `O(agent, action | atom, ...)`.
- `#` starts a comment.

Checks: every head variable is bound by a positive condition; variables in a `not` condition are
also bound positively; labels are unique; a rule cannot be its own exception; `unless` targets must
exist; the `unless` graph must have no cycles.

## Two encodings, one source

Encoders write the `deontic` file. `to_dyadic` derives the `dyadic` file from it by moving a
norm's `if` conditions inside the norm (`if c then O(a, b)` → `O(a, b | c)`), keeping the same
`id`, `[source]` and labels. Either side may then be edited. `compare_encodings` matches rules by
label and reports every `missing-encoding`, `missing-rule` and `rule-differs` (modality, agent,
action, conditions, exceptions or priority). A divergence is a finding about ambiguity in the
source text; it is reported, never suppressed. The comparison is syntactic: renaming a variable
counts as a divergence.

## Reference evaluator

`evaluate(files)` derives facts to a fixpoint, applies `unless` defeat until stable, and reports a
conflict for any two undefeated norms on the same ground agent and action with modalities O/F or
P/F. Unequal priorities resolve the conflict for the higher one; equal priorities leave it
unresolved. Dyadic `| given` conditions are read by factual detachment. `not` is rejected here;
negation belongs to the ASP backend.

## CLI

```sh
python -m app.rulespec validate  PATH...    # exit 1 on any error
python -m app.rulespec conflicts PATH...    # exit 2 when a conflict is unresolved
python -m app.rulespec dyadic    SRC OUTDIR # write derived dyadic files
```

## Pilot fixture

`tests/seeded-faults/np-art57-sch5/` encodes Article 57(1) and Schedule 5 items 2–5 of the
Constitution of Nepal (2015) with one seeded contradiction, described in its `faults.toml`.
The source text is a pilot excerpt marked `verified = false` until the corpus ingest checks it
against the official text.
