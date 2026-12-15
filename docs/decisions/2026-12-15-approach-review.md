# Approach review: is the laws-lean plan the right one?

- **Date:** 2026-12-15
- **Status:** proposed — awaiting a decision on each recommendation
- **Scope:** `docs/PLAN.md`, `README.md`, `app/rulespec`, `app/rulesolve` at commit `1facc9d`
- **Method:** three new public research questions, each answered independently by three sandboxed
  web workers (Lean and proof assistants for law; formalisms for competence allocation; LLM
  translation and evaluation), reconciled at claim level, plus a reading of the code. The earlier
  research bundle (`docs/RESEARCH.md`) was not used as input; it was compared only afterwards.

## Why the repo exists

The goal is a public, static webapp that formally checks Nepal's regulations, and later the
Constitution, and publishes every finding with its verbatim clause, the formal rule, a solver
witness and a counter-argument. The phase 0 pilot takes the federal/provincial/local competence
allocation (Article 57, Schedules 5–9), the emergency and amendment articles, and two or three
subordinate acts.

It belongs to a visible 2025–26 wave of "constitution in Lean" projects: LeanVidhan for India's
Constitution, chiLEAN for Chile's, hukum-id-lean for Indonesian income tax, Dhaal for Indian
income tax, and lean-us-law for US statutes. Those projects are useful mainly as a warning (see
finding 3).

## Verdict

The framework is sound and matches the best practice that the evidence supports:

- per-provision files with source spans, versions and status (`llm-suggested` → `draft` → `formal`
  only with sign-off);
- defeasible rules with explicit priorities;
- an SMT solver for witnesses and an ASP solver for exceptions;
- an LLM as a drafter only, behind human gates;
- seeded faults, a gold set and lawyer precision ratings.

Three central design choices are wrong or unresolved, and two components are missing. The phase 0
exit gate would currently pass without showing that the tool tells us anything true about Nepal's
law.

## What the evidence confirms

1. **"Verified" can only mean "proved about a formal model".** All three workers independently
   agreed: a proof assistant or solver checks properties of an encoding, never the legal text or
   its meaning. The faithfulness of the encoding to the law cannot be machine-proved. It rests on
   human review and tests. Catala's own authors make this point, and Catala's F* compiler proof
   covers a language subset that is not used in the production compiler ([Merigoux et al. 2021]).
   The plan's provenance machinery (version pin, span, status, sign-off) is exactly what such a
   claim needs. Keep it.
2. **Rules with exceptions need non-monotonic semantics.** Default logic (Lawsky), Catala's
   prioritised default calculus, Governatori's defeasible deontic logic and ASP all model "applies
   unless". Clingo is a well-supported choice ([Lawsky 2017], [Lim et al. 2022]).
3. **SMT is the right tool for concrete witnesses.** CUTECat, an SMT-backed tester for Catala,
   found all 20 manually confirmed injected issues and rediscovered a known ambiguity in French
   housing benefits ([CUTECat 2024]). That also shows seeded-fault testing is established practice,
   if rarely reported.
4. **LLMs as drafters, not translators.**
   - Translating an Australian code into defeasible deontic logic reached a full-rule F1 of about
     0.74 at best ([Horner et al. 2025]).
   - Even after SMT round-trip checking and repair, 9–15% of solver-passing rules still drifted in
     meaning ([Amrollahi et al. 2026], preprint).
   - The plan's "never zero-shot, human sign-off" rule is necessary, not optional.
5. **Translation is a separate source of error.** Official English translations of law are
   typically non-authoritative; Japan's Ministry of Justice states this outright. No study measured
   the extra error from formalising via a translation. Catala lets lawyers encode in the
   authoritative language. The plan's human translation gate is right.

## What is wrong or unresolved

### 1. Competence norms are modelled as permissions and prohibitions; they are powers

This is the most important finding. All three workers converged on it independently.

**The problem.** Article 57 and Schedules 5–9 confer legislative power. In Hohfeld's terms that is
a power, and the other levels have a disability.
- A province legislating on a Schedule-5 matter does not violate a prohibition. The law it makes
  is invalid (ultra vires), or void to the extent of inconsistency under Article 57's
  inconsistency clauses.
- Jones and Sergot formalise exactly this split: an actor can hold a power while being forbidden
  to use it, and an unauthorised act can be ineffective without breaching any duty ([Jones &
  Sergot 1996], [Hohfeld 1913], [Spaak 2003]).

**What the pilot does now.** It encodes `P(federation, legislate(X))` and the interpretive
`F(province, legislate(X))`. Its seeded contradiction is P vs F on `legislate(central_bank)`. That
is a category error: the real question is whether a provincial central-bank law would be valid.
`rulesolve` compounds it by mapping P to "the action happens", so a permission becomes a fact.

**What the model should have.** A constitutive layer:
- `power(Level, Matter)` from the exclusive lists (Schedules 5, 6, 8);
- shared powers from the concurrent lists (Schedules 7, 9), with a paramountcy priority;
- `disability` for the other levels where the list is exclusive;
- a residual default to the Federation (Article 58), written with ASP default negation;
- `valid(Law)` derived from the enacting level's power over the law's matters.

**What it should look for.**
- Overlap: the same matter in two exclusive lists.
- Validity: a subordinate act regulating a matter its level has no power over.
- Unresolved priority on a concurrent matter.

Gaps cannot occur by construction, because the residual clause closes them. A gap finding would
therefore be an artefact.

Keep O/P/F for provisions that really impose duties, such as deadlines and procedures under
Articles 134 and 136.

### 2. The deontic-vs-dyadic pair cannot detect ambiguity

**The problem.** `to_dyadic` rewrites `if c then O(a,b)` as `O(a,b | c)`, and the evaluator reads
the dyadic form by factual detachment. The two encodings are therefore logically equivalent by
construction. They diverge only when someone edits one of them, and the comparison is syntactic,
so renaming a variable counts as a "finding". The signal the plan relies on ("disagreement is a
signal of ambiguity") cannot arise from the source text.

**What the evidence supports instead.**
- Standard and dyadic deontic logic differ on contrary-to-duty structures, such as an obligation
  that applies after another is violated. Benzmüller et al.'s GDPR example is inconsistent in
  standard deontic logic and consistent in a dyadic logic ([Benzmüller et al. 2018]). The pilot's
  competence domain has no such structure.
- The established ambiguity measure is **independent encoders**. Expert coders encoding the same
  provision show low agreement ([Witt et al. 2024], via [Horner et al. 2025]).
- Formalisations that look alike structurally still disagree on many concrete cases. So the
  comparison has to be **behavioural**: run both encodings over the same case universe and diff
  the outcomes ([Vernie & Grabmair 2026]).
- The original research bundle recommended exactly this. The plan drifted from it.

**Recommendation.**
- Replace the deontic/dyadic axis with two independently authored encodings: two humans, or a
  human and a model from a different family.
- Compare them semantically with the solver over an enumerated case universe.
- Keep a dyadic form only for provisions with contrary-to-duty structure.

### 3. Lean's role is unresolved, yet it is in the project's name

The README promises "LEAN-verifying". The plan gives Lean one job, "prove the encoder correct, later".

**Where the evidence says a proof assistant adds value over SMT or ASP:**
- properties over unbounded domains, such as tax or fee monotonicity for all incomes, or
  date arithmetic;
- open-textured terms, left as abstract functions so that results hold for any interpretation
  ([Bailey 2022]);
- independently re-checkable certificates;
- theorems about the checker itself.

**Where it adds nothing:** checking finite rule sets for consistency, which is the whole phase 0
pilot. The solvers do that automatically.

**Encoder proofs are a poor first target.** Catala needed a research team and still covered only
a subset.

**The 2026 Lean projects show the failure mode to avoid.**
- chiLEAN's "contradiction" label certifies only that two quotations exist; whether they really
  conflict is left to legal interpretation.
- LeanVidhan separates 291 textual theorems from 99 about programmed interpretations.
- Most "theorems" in these projects are structural checks.

The useful ones are computational. Dhaal proved that Indian tax before cess grows no faster than
income, and found a take-home cliff once the 4% cess is added.

**Decision needed:**
- **(a)** Make Lean the specification language for the provisions where it adds value. That means
  a computational regulation (a Nepali tax or fee schedule, or a deadline regime) and
  for-any-interpretation proofs, with Z3 and clingo as the automation for finite checks.
- **(b)** Keep the solver plan and stop describing the project as Lean verification.

Option (a) fits the stated aim ("verify the regulations"). It also aims the pilot at the kind of
provision where formal methods have the strongest record.

### 4. Missing component: a matter ontology

**Why it is needed.** Overlap and validity findings depend on knowing which matters each schedule
item and each act covers, and how matters relate: same, broader, narrower or overlapping. Schedule
items are natural-language phrases ("central planning, central bank, finance policy…"). Today the
pilot turns them into string constants (`central_bank`), so two lists can only "overlap" if an
encoder typed the same constant.

**What it should be.** A curated matter ontology, with a source span for every node and human
sign-off. This is where most of the real legal judgement lives, and the plan has no place for it.

**How it changes the findings.** A finding should state which ontology edges and which
interpretive rules sit in its core. The pilot's own `art57_1_exclusive` is an example: it is an
encoder's reading, not words of the text.

### 5. The evaluation measures the checker, not the encoding

**The problem.** A recall of at least 90% on faults seeded into `.rule` files tests the solver.
The dominant error source is the text-to-rule step, and seeded rule-level faults never exercise
it. The phase 0 gate should also measure fidelity.

**What to add:**
- **Agreement between independent encoders** on the pilot, which feeds finding 2.
- **Lawyer-written behavioural test cases** for each provision, with boundary values, as Catala and
  OpenFisca practise.
- **Source-level mutations:** delete an "except" or swap a schedule entry in the text, then check
  whether the pipeline notices once the encoding step is re-run.

## Proposed changes

| # | Change | Where | Phase |
|---|---|---|---|
| 1 | Add a constitutive layer: `power`, `disability`, `valid`; re-encode the Art. 57 pilot; re-seed faults as overlap and invalidity | `rulespec` schema `@1`, pilot fixture | 0 |
| 2 | Replace the deontic/dyadic pair with two independent encodings and a semantic diff over a case universe | `rulespec/encoding.py`, phase 0 gate | 0 |
| 3 | Decide Lean's role; if (a), add one computational Nepali regulation to the pilot and a Lean backend for it | `PLAN.md` §4.2, phase 0 scope | 0 |
| 4 | Add a matter ontology with source spans and sign-off; report the ontology edges and interpretive rules behind each finding | new `app/ontology` or `data/ontology` | 0 |
| 5 | Phase 0 gate: encoder agreement, lawyer test cases and source-level mutations alongside seeded-fault recall | `PLAN.md` §6–7 | 0 |
| 6 | Encode from the authoritative Nepali text where possible; link each rule to both the Nepali and the English span | `[source]` schema | 1 |

## What would change this assessment

- If a Nepal-specific doctrine treats a breach of competence as a violation with a sanction rather
  than as invalidity, finding 1 weakens to "model both".
- If the project's purpose is mainly structural auditing of the corpus (cross-references,
  amendment replay, dangling citations), the competence model matters less. In that case
  LeanVidhan or chiLEAN-style tooling is closer to the target.
- If phase 0 shows that independent encoders agree almost perfectly on the competence lists, the
  ambiguity signal there is small, and the effort belongs in computational regulations.

## Sources

Preprints and unreviewed repositories are marked. The workers read most sources directly; a few
came only from search summaries and are marked as such.

- [Merigoux et al. 2021] Catala: A Programming Language for the Law, ICFP. https://arxiv.org/abs/2103.03198
- [Lawsky 2017] A Logic for Statutes, Florida Tax Review 21(1). https://scholarship.law.ufl.edu/ftr/vol21/iss1/2
- [Lim et al. 2022] Automating Defeasible Reasoning in Law. https://arxiv.org/abs/2205.07335
- [CUTECat 2024] SMT-backed concolic testing of Catala programs. https://arxiv.org/abs/2410.18212
- [Horner et al. 2025] LLM translation into defeasible deontic logic (Australian TCP Code). https://arxiv.org/abs/2506.08899
- [Amrollahi et al. 2026] Round-trip SMT verification of 150 Texas Transportation Code rules (preprint). https://arxiv.org/abs/2604.25031
- [Vernie & Grabmair 2026] By Their Fruits You Will Know Them, EMNLP. https://aclanthology.org/2026.emnlp-main.2011.pdf
- [Witt et al. 2024] Encoding legislation: a methodology… (cited via Horner et al.; agreement statistic not checked). https://dro.deakin.edu.au/articles/journal_contribution/Encoding_legislation_a_methodology_for_enhancing_technical_validation_legal_alignment_and_interdisciplinarity/25763028
- [Benzmüller et al. 2018] First Experiments with a Flexible Infrastructure for Normative Reasoning. https://arxiv.org/abs/1804.02929
- [Jones & Sergot 1996] A Formal Characterisation of Institutionalised Power. https://www.doc.ic.ac.uk/~mjs/publications/InstitPower.pdf
- [Hohfeld 1913] Some Fundamental Legal Conceptions as Applied in Judicial Reasoning. https://archive.org/download/jstor-785533/785533.pdf
- [Spaak 2003] Norms that Confer Competence, Ratio Juris 16(1). https://doi.org/10.1111/1467-9337.00225
- [Bailey 2022] Debugging tax forms with formal verification (Lean; ProLaLa talk recap). https://gauntlet173.github.io/post/debugging_tax_forms_with_formal_verification
- [Han et al. 2026] Law and Order: Tax Law Autoformalization, Lean 4 (preprint). https://arxiv.org/abs/2610.02792
- Constitution of Nepal 2015, Articles 57–58 and Schedules 5–9 (Constitute Project translation). https://www.constituteproject.org/constitution/Nepal_2015.pdf
- Japanese Law Translation, statement on the legal effect of translations. https://www.japaneselawtranslation.go.jp/
- 2026 Lean law repositories (unreviewed): https://github.com/Kuberwastaken/leanvidhan,
  https://github.com/maria-rcks/chiLEAN, https://github.com/sayyadirfanali/dhaal,
  https://github.com/thoriqakbar0/hukum-id-lean, https://github.com/lexifina/lean-us-law
