# Findings 3: claude worker — limits, detectable flaw classes, and the experiment

## Sources
- S4.1 primary 2021-08-30 https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.html | LegalRuleML Core Specification Version 1.0 (OASIS Standard, 30 Aug 2021): defeasibility, deontic operators, negation; mapped to Modal Defeasible Logic; an exchange format, not a reasoner
- S4.2 primary 2021-03-02 https://arxiv.org/abs/2103.03198 | Catala is a default-logic-based language for law, applied to US tax §121 and French family benefits, where it found a bug in the official implementation; its compilation scheme is formalised in F*
- S4.3 primary unknown https://arxiv.org/pdf/2606.23913 | "Closing the Loop: Formally Verified Law as a Reward Signal for Self-Improving Legal AI" (LLM-to-logic pipelines using SMT/Prolog verification; caveats about unfaithful formalisation, hidden assumptions, and a gap between benchmark accuracy and logical faithfulness)
- S4.4 primary unknown https://arxiv.org/pdf/2604.14607 | "GDPR Auto-Formalization with AI Agents and Human Verification" (active line of work keeping humans in the loop)
- S4.5 secondary unknown https://arxiv.org/pdf/1910.07004 | NAI Suite supports computer-assisted formalisation of legal texts and automated normative reasoning
- S4.6 secondary unknown https://www.constituteproject.org/constitution/Nepal_2016?lang=en | Several English versions of the Constitution of Nepal 2015 exist: official, unofficial, and amended to 2020

## Claims
- C4.1 [high] {S4.1} LegalRuleML Core Spec 1.0 was approved as an OASIS Standard on 30 Aug 2021; it supports defeasibility, deontic operators and negation, and has been mapped to Modal Defeasible Logic; it is an exchange format, not a reasoner.
- C4.2 [high] {S4.2} Catala is a default-logic-based language for law, applied to US tax §121 and French family benefits, where it found a bug in the official implementation; its compilation scheme is formalised in F*.
- C4.3 [medium] {S4.3} The literature reports LLM-to-logic pipelines that use SMT or Prolog verification, with caveats about unfaithful formalisation, hidden assumptions, and a gap between benchmark accuracy and logical faithfulness.
- C4.4 [medium] {S4.4} GDPR auto-formalisation with AI agents plus human verification is an active line of work that keeps humans in the loop.

## Against
- The worker's searches found no machine-checked formalisation of a national constitution in Lean, Coq or Isabelle, and could not confirm the projects named in the question (e.g. "Formalisations of Constitutions", "Constitutionalism-4.0"); this is a negative search result, not proof that none exist.
- Ambiguity and over-/under-inclusion cannot be decided formally; they show up only as divergence between alternative formalisations. Most flagged "contradictions" are probably artefacts of the formalisation, or intended exceptions and lex specialis/lex posterior resolution that was not modelled.
- No reliable published false-positive rates for legal consistency checking were found.
- Strongest alternative interpretation: formal verification of a constitution may be the wrong goal. Constitutions are deliberately open-textured and rely on judicial interpretation and principles balancing; formal methods should be used for narrow, procedural, computational or competence-allocation provisions, and for structured argument mapping, rather than for contradiction hunting across the whole text.

## Gaps
- No machine-checked constitution formalisation in Lean, Coq or Isabelle was found; existing ones may be missed by the search.
- The maturity of ASP, argumentation frameworks or event calculus tools was not verified in this session.
- Arxiv IDs with 2026 dates came from search results and were not independently verified at the time the worker wrote (the coordinator later confirmed they resolve).
- The exact Nepal Law Commission URL and the current amended text were not confirmed by the worker.

## Experiment design (worker's proposal)
- Corpus: official English and Nepali texts from the Law Commission or Ministry, or the Constitute Project unofficial translation; fix a dated, amended version and note that translations differ.
- Scope: pick about 3-5 areas (e.g. fundamental rights with limitation clauses, federal/provincial/local list schedules, emergency powers, amendment procedure, appointment/tenure rules) plus a few subordinate acts and regulations.
- Pipeline: (1) segment into articles/clauses/cross-references and build a reference graph — cross-reference cycles and dangling references can be checked without any logic; (2) an LLM proposes structured rules in an intermediate representation (LegalRuleML-like or defeasible deontic form), each rule keeping its source span; (3) human lawyers validate a sample and you measure extraction precision/recall against a hand-built gold set for one chapter; (4) run checks: SMT/SAT consistency, defeasible-logic conflict detection with explicit priority principles, competence-list overlap between federal/provincial/local lists, reachability and gap analysis; (5) have an LLM generate counter-arguments, each re-checked against the formal model.
- Report: static HTML; each finding links to the exact source text, the formal rule, a minimal unsat core or counterexample, a confidence rating, and a status field of "formal / heuristic / LLM-suggested".
- Evaluation: seed known faults (mutation testing) to measure recall; have lawyers rate the precision of findings; compare findings across two independent formalisations and treat disagreement as a sign of ambiguity.
- Caveats to state in the report: findings are hypotheses for legal review, not legal conclusions, and courts resolve tensions that the formal model will flag as conflicts.