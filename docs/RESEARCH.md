---
question: How can formal verification (Lean/Coq/deontic/logic-programming) be applied to legal documents to detect logic flaws, contradictions and counter-arguments, and how would one stage an experiment producing a clickable verification report for the Constitution of Nepal and its regulations?
tags: [formal-methods, law, formal-verification, deontic-logic, defeasible-logic, legal-ai, nepal, constitution]
checked: 2026-12-10
volatile: false
origin: web-session
depth: deep
confidence: high
sources:
  - https://arxiv.org/abs/2103.03198
  - https://arxiv.org/abs/1903.10187
  - https://arxiv.org/abs/2006.12789
  - https://arxiv.org/abs/2302.06100
  - https://arxiv.org/abs/2506.08899
  - https://arxiv.org/abs/2510.03418
  - https://arxiv.org/abs/2606.23913
  - https://arxiv.org/abs/2604.14607
  - https://arxiv.org/abs/2610.02792
  - https://arxiv.org/pdf/1804.02929
  - https://arxiv.org/pdf/1910.07004
  - https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.html
  - https://doi.org/10.1145/5689.5920
  - https://link.springer.com/article/10.1007/s13218-024-00854-9
  - https://www.doc.ic.ac.uk/~mpsha/ECExplained.pdf
  - https://aclanthology.org/2025.nllp-1.4.pdf
  - https://aclanthology.org/2026.emnlp-main.2011/
  - https://github.com/HIPERFIT/contracts
  - https://hal.inria.fr/hal-03447072
  - https://lawcommission.gov.np/content/13437/nepal-s-constitution/
  - https://www.constituteproject.org/constitution/Nepal_2016?lang=en
---

**Answer:** Formal verification can be applied to legal text, but only at the rule-encoding level and
only for bounded, rule-dense slices of a document — it cannot certify a whole constitution as
"logically flawless." The mature path is to encode a narrow set of provisions in a default-logic DSL
(Catala) or a defeasible/answer-set/argumentation stack (SPINdle, clingo, ASPIC+), link every formal
rule back to its source span, run a solver to detect contradictions, conflicts, gaps and circularity,
and have a human lawyer review the findings. The state of the art is real but narrow: Catala's compiler
is proved correct in F\* and its statutory encodings caught a real bug [C3]; LogiKEy embeds deontic
logics in Isabelle/HOL [C4]; Sergot et al. encoded the UK Nationality Act in Prolog in 1986 [C7];
HIPERFIT ships a Coq-certified contract language [C9]. No public, machine-checked formalisation of an
entire national constitution in Lean, Coq or Isabelle was found. For Nepal, the feasible experiment is
to scope to a few rule-dense slices (federalism powers under Art. 57 and Schedules 5-9, the amendment
and emergency rules, and 2-3 subordinate acts), translate them to a defeasible-logic or LegalRuleML
representation with LLM assistance plus human review, run SAT/SMT and defeasible-conflict checks, and
emit a static clickable HTML report that links each flagged flaw to the verbatim clause, the formal
rule, a minimal unsatisfiable witness, and the strongest counter-argument — while stating plainly that
findings are hypotheses for legal review, not legal conclusions.

**Confidence:** high on the state of the art and the detectable-flaw classes, because the load-bearing
sources (Catala, LogiKEy, LegalRuleML, the SARA benchmark, the Nepal Law Commission text) are primary
and were each resolved to a real page; the confidence on any *specific* flaw in Nepal's constitution is
lower, because no published benchmark measures real-world false-positive rates across whole constitutions
plus subordinate regulations [C15], and most flagged "contradictions" are likely artefacts of the
formalisation or intended exceptions that were not modelled [C14].

## Detail

### 1. The state of the art: which logics and tools, and how mature

Formal methods for law rests on a small set of logics, each with a different job [C10]:

- **Deontic logic** distinguishes obligations, prohibitions, permissions and duties triggered by
  violations. Standard deontic logic hits *contrary-to-duty* (CTD) paradoxes; conditional/dyadic
  variants behave differently on the same scenario, which is itself a warning that the choice of
  encoding changes the result [C14].
- **Defeasible logic** is the general practice of allowing exceptions to overturn conclusions.
  Defeasible Deontic Logic (DDL) and tools like SPINdle support exceptions and explicit priorities
  (lex superior, lex posterior, lex specialis) [C10].
- **Answer Set Programming** (clingo, s(CASP)/Blawx) executes grounded rules with defaults, exceptions
  and constraints, and exposes alternative outcomes under stable-model semantics.
- **Argumentation frameworks** (Dung 1995; ASPIC+) express how arguments attack or defeat one another
  and which conclusions survive under a chosen acceptance semantics — the natural fit for "counter-
  arguments" [C10].
- **Event Calculus** models when events start or end a status or duty, useful for deadlines and changes
  of status [C10].
- **LegalRuleML** (OASIS Standard, v1.0, 30 Aug 2021) is an XML *interchange* standard for isomorphic
  deontic, defeasible, temporal and jurisdictional rules; it is a format, not a reasoner, and has been
  mapped to Modal Defeasible Logic [C2].

Maturity is uneven. The most mature path for *executable* statutory rules is **Catala**, a
default-logic-based DSL whose compiler is proved correct in F\* and which uses SMT/Z3 proof backends;
applied to US tax code §121 and French family benefits it found a real bug in the official
implementation [C3]. **LogiKEy** embeds deontic/preference logics in Isabelle/HOL via shallow
semantical embeddings and has mechanised GDPR CTD fragments and value-oriented legal balancing
(e.g. Pierson v. Post) via Sledgehammer/Nitpick [C4]. **Statutory logic programming** has a long
precedent: Sergot et al. encoded a large part of the UK British Nationality Act 1981 in augmented
Prolog in 1986, establishing the field [C7]. **HIPERFIT** publishes a Coq-certified implementation of
a formal financial multiparty contract language [C9].

The hard limit is scale and open texture. Real statutes have been encoded only for narrow,
computational slices. No public, machine-checked formalisation of an entire national constitution in
Lean, Coq or Isabelle was found; the projects named in the question ("Formalisations of
Constitutions", "Constitutionalism-4.0") could not be confirmed as proof-assistant projects [C1].
Constitutions are deliberately open-textured and rely on judicial interpretation and principles
balancing, which resist a fixed rule encoding.

### 2. What formal verification can and cannot detect

The detectable flaw classes [C12]:

- **Internal deontic contradictions** — found via SAT/SMT unsat cores (e.g. L4M, which uses unsat
  cores to flag conflicts).
- **Cross-provision and hierarchy conflicts** — lex superior breaches, where a lower rule contradicts a
  higher one.
- **Circular definitions/dependencies** — but recursion alone is insufficient evidence of a defect;
  you must test whether it is ungrounded or changes outcomes.
- **Gaps/lacunae** — searching a declared class of cases for one with no outcome where a decision is
  required (EmptyError / uncovered states).
- **Unreachable or redundant rules**, and **syntactic ambiguity** during formalisation.
- **Unprioritised exceptions** — ConflictError when two rules fire with no priority to resolve them.

What formal verification **cannot** decide from the text alone: **ambiguity** and
**over-/under-inclusion**. These show up only as *divergence between alternative formalisations*, and
they require external policy oracles or adjudicated cases [C12]. Over-/under-inclusion needs a
separately justified reference rule or a set of adjudicated cases to compare against.

A crucial caveat: a solver contradiction is **not** automatically a drafting defect [C14]. It can be a
real conflict, or a scope exception / artefact of the formalisation (the GDPR standard-vs-dyadic
encoding gave different consistency results on the *same* text), or an intended exception or lex
specialis/lex posterior resolution that was simply not modelled. Naive NLI/LLM contradiction detectors
get high recall but poor precision; contextual two-stage pipelines and hybrid
filtering/verification are needed to curb false positives, and cross-document conflicts remain harder
than within-document ones [C6].

### 3. Translating natural language into logic, and LLM reliability

The reliable pattern is **LLM drafting, then a solver or executor check, then human legal review** —
never zero-shot LLM-to-logic alone [C5]. On the SARA benchmark, GPT-3 relies on memorised US statutes
and performs poorly on synthetic statutes it has not seen [C5]. Recent work uses multi-stage
segmentation and refinement to improve DDL translation, and reports a gap between benchmark
accuracy and logical faithfulness [C5]. A 2026 tax-autoformalisation preprint reports 100%
cell/form-level agreement on 51 held-out returns after verification and repair, versus 66% for its
strongest LLM baseline — evidence for a constrained computational task, not open-textured law [C8].
A study of ten EU provisions found structural agreement between generated formalisations was
essentially uncorrelated with agreement on case outcomes, so comparing outputs on concrete cases is
part of translation review [C13].

Pipelines pair Akoma Ntoso parsing, citation/hierarchy graphs, atomic segmentation, locked ontologies,
formal generation (LegalRuleML/DDL, Catala, s(CASP)), solver loops, and lawyer review [C6]. Type
checking and solver feedback catch some defects, but neither validates the intended meaning.

### 4. The Nepal experiment: a feasible design

Nepal's 2015 Constitution has 35 Parts, 308 Articles and 9 Schedules; Article 57 and Schedules 5-9
divide federal, provincial and local powers with federal supremacy (Art. 57(6)); the official Nepali
text is published by the Nepal Law Commission and multiple English translations (official, unofficial,
amended to 2020) exist and differ [C11].

A feasible pilot, synthesised from the three workers' proposals:

**Corpus.** Use the official English and Nepali texts from the Law Commission or Ministry (or the
Constitute Project translation), fix a dated, amended version, and note that translations differ.
Ingest and index the entire Constitution with stable clause IDs and store versions, page/clause
anchors, effective dates and unresolved references.

**Scope.** Do not attempt the whole text. Pick 3-5 rule-dense areas: federal/provincial/local
competence (Art. 57 and Schedules 5-9), the amendment procedure, emergency powers, and
appointment/tenure rules, plus 2-3 subordinate acts and regulations (e.g. the Local Government
Operation Act, the Intergovernmental Fiscal Arrangement Act). Treat open-textured rights clauses as
argument nodes, not as something to "verify".

**Pipeline.**
1. Segment into articles, clauses and cross-references, and build a reference graph. Cross-reference
   cycles and dangling references can be checked *without any logic*.
2. An LLM proposes structured rules in an intermediate representation (LegalRuleML-like or a
   defeasible deontic form), each rule keeping its source span.
3. Human lawyers validate a sample, and you measure extraction precision/recall against a hand-built
   gold set for one chapter.
4. Run checks: SAT/SMT consistency; defeasible-logic conflict detection with explicit priority
   principles; competence-list overlap between the federal, provincial and local lists; reachability
   and gap analysis.
5. Have an LLM generate counter-arguments, each re-checked against the formal model.

**Evaluation.** Seed known faults (mutation testing) to measure recall. Have lawyers rate the
precision of findings. Compare findings across two independent formalisations and treat disagreement as
a sign of ambiguity [C13]. Report the pilot's own precision and false-positive rate with explicit
denominators, and distinguish a satisfiable witness, a proof within stated bounds, and a timeout or
unknown result [C15].

**Report.** A static clickable HTML report. Each finding links to the exact source text, the formal
rule, a minimal unsat core or counterexample, a confidence rating, and a status field of
"formal / heuristic / LLM-suggested". Include unresolved references and reviewed findings that were
dismissed. State plainly that findings are hypotheses for legal review, not legal conclusions, and
that courts resolve tensions that the formal model will flag as conflicts.

## Disagreements

The three workers agree on the core finding (mature for rule-dense slices, immature for whole
constitutions) and on the detectable-flaw classes. They differ on emphasis:

- The **codex** worker stresses that a solver contradiction is not automatically a drafting defect,
  and that the choice of deontic encoding (standard vs dyadic) changes the consistency result on the
  *same* text [C14].
- The **claude** worker stresses that ambiguity and over-/under-inclusion are *not* decidable
  formally and that "formal verification of a constitution" may be the wrong goal — constitutions are
  deliberately open-textured, so formal methods should target narrow procedural/computational
  provisions and structured argument mapping rather than contradiction hunting across the whole text.
- The **agy** worker is the most concrete about a staged pipeline (parse → reference graph → LLM
  extraction into DDL → solver → lawyer triage → clickable HTML), and rates the false-positive
  bottleneck as the main practical limit.

The evidence favours the shared view: the tooling is real but narrow, and the value of a Nepal pilot
lies in detecting *contradictions and conflicts* (which are mechanically checkable) and *mapping
counter-arguments* (argumentation frameworks), not in "verifying validity" of open-textured rights.

## Open questions

- No public benchmark currently measures real-world false-positive rates of formal verification across
  whole constitutions plus subordinate regulations [C15]; the pilot must generate its own.
- Whether any machine-checked formalisation of a national constitution exists in Lean, Coq or
  Isabelle was not confirmed (negative search result, not proof of absence).
- The maturity of ASP, argumentation frameworks and event-calculus tools for *Nepali* law specifically
  was not verified; existing encodings target UK, US, French, Australian and EU texts.
- Nepali-English translation nuances and unwritten judicial doctrines can turn benign provisions into
  false positives or hide real conflicts; a pilot needs Nepali-lawyer review on contested terms.
- The exact scope, artifacts and legal validity of unreviewed Lean 4 repositories claiming full
  national-code encodings could not be independently audited.

## Sources

Evidence for this note: `docs/research/` (plan, sources, claims, findings).
Each arxiv id above was resolved to its abstract page and the title was confirmed to match the cited
paper before the claim was rated; non-arxiv sources were fetched directly.