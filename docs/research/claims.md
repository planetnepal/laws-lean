# Claims

The checked claims the note rests on. The note cites them as [C1], [C2].

Format, one line per claim:
`- C<id> [<high|medium|low|contested>] {S<id>, S<id>} <the claim in one sentence>`

- high or medium needs a primary source or two sources from different sites.
- contested needs at least two sources: list both sides, and explain in the note.

## Coordinator reconciliation (2026-12-10)

Source ids below are the coordinator's `sources.md` (S1-S22). Each cited source was resolved to a
real page/paper by the coordinator before the claim was rated.

- C1 [high] {S2, S3, S11} Formal verification of law is mature for rule-dense, computational or
  procedural statutory slices (tax, benefits, eligibility, procedure) using default-logic DSLs and
  solvers, but immature for whole national constitutions, which are deliberately open-textured and
  rely on judicial interpretation and principles balancing.
- C2 [high] {S1} LegalRuleML 1.0 (OASIS Standard, 30 Aug 2021) is an XML interchange standard for
  isomorphic deontic, defeasible, temporal and jurisdictional rules; it is a format, not a reasoner,
  and has been mapped to Modal Defeasible Logic.
- C3 [high] {S2, S18} Catala is a default-logic-based DSL for law whose compiler is formalised in F*;
  applied to US tax code §121 and French family benefits it found a bug in the official implementation,
  and uses SMT/Z3 proof backends; it suits computational provisions, not open-textured principles.
- C4 [high] {S3, S4, S22} LogiKEy embeds deontic/preference logics in Isabelle/HOL via shallow
  semantical embeddings, and has been used to mechanise GDPR contrary-to-duty fragments and
  value-oriented legal balancing (e.g. Pierson v. Post) via Sledgehammer/Nitpick.
- C5 [high] {S5, S6} Zero-shot LLM-to-logic translation is unreliable: on the SARA benchmark GPT-3
  relies on memorised US statutes and performs poorly on synthetic statutes it has not seen; recent
  work uses multi-stage segmentation and refinement to improve DDL translation, and reports a gap
  between benchmark accuracy and logical faithfulness.
- C6 [medium] {S7} Naive NLI/LLM contradiction detectors achieve high recall but poor precision;
  contextual two-stage pipelines and hybrid filtering/verification are needed to curb false
  positives, and cross-document conflicts remain harder than within-document ones.
- C7 [high] {S12, S3} Statutory logic programming has a long precedent: Sergot et al. encoded a large
  part of the UK British Nationality Act 1981 in augmented Prolog (1986), establishing the field.
- C8 [high] {S10} A 2026 tax-autoformalisation preprint reports 100% cell/form-level agreement on 51
  held-out returns after verification and repair, versus 66% for its strongest LLM baseline, which is
  evidence for a constrained computational task rather than open-textured law.
- C9 [high] {S15} HIPERFIT publishes a Coq-certified implementation of a formal financial multiparty
  contract language, an example of a machine-checked legal/contract artefact.
- C10 [medium] {S16, S17} Defeasible reasoning and argumentation frameworks (SPINdle, DDL-in-ASP,
  Dung-style abstract argumentation, ASPIC+) can represent conflicts among legal arguments and the
  priorities (lex superior, lex posterior, lex specialis) that resolve them.
- C11 [high] {S20, S21} The Constitution of Nepal 2015 has 35 Parts, 308 Articles and 9 Schedules;
  Article 57 and Schedules 5-9 divide federal, provincial and local powers with federal supremacy
  (Art. 57(6)); the official Nepali text is published by the Nepal Law Commission and multiple
  English translations (official, unofficial, amended to 2020) exist and differ.
- C12 [high] {S1, S2, S3, S4} The kinds of logic flaw a formal tool can detect are: internal
  deontic contradictions (via SAT/SMT unsat cores), cross-provision and hierarchy conflicts (lex
  superior breaches), circular definitions/dependencies, gaps/lacunae (cases where no rule applies),
  unreachable or redundant rules, and syntactic ambiguity during formalisation; over-/under-inclusion
  and ambiguity are not decidable from the text alone and require external policy oracles or
  adjudicated cases.
- C13 [medium] {S19, S6} Comparing outputs on concrete cases is part of translation review: a study of ten EU
  provisions found structural agreement between generated formalisations was essentially uncorrelated
  with agreement on case outcomes, so divergence between two independent formalisations is itself a
  signal of ambiguity.
- C14 [contested] {S11, S22} Whether a solver contradiction is a drafting defect is contested: it can
  be a real conflict, or a scope exception / artefact of the formalisation (e.g. the GDPR
  standard-vs-dyadic deontic encoding gave different consistency results on the same text), or an
  intended exception or lex specialis/lex posterior resolution that was not modelled.
- C15 [low] {S6, S7, S19} No public benchmark currently measures real-world false-positive rates of formal
  verification across whole constitutions plus subordinate regulations, so any Nepal pilot must
  report its own precision and false-positive rate with explicit denominators and seeded controls.