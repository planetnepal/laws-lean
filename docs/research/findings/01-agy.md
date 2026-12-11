# Findings 1: agy worker — state of the art and the Nepal experiment design

## Sources
- S2.1 primary 2021-03-02 https://arxiv.org/abs/2103.03198 | Catala: a default-logic DSL for law; compiler verified in F*; SMT/Z3 backends; applied to US IRC §121 and French tax/benefits, catching real government bugs
- S2.2 primary 2019-03-26 https://arxiv.org/abs/1903.10187 | LogiKEy: shallow semantical embeddings of deontic/preference logics in Isabelle/HOL; GDPR CTD fragments
- S2.3 primary 2020-06-18 https://arxiv.org/abs/2006.12789 | LogiKEy in Isabelle/HOL formalises value-oriented legal balancing (Pierson v. Post)
- S2.4 primary 2021-08-30 https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.html | LegalRuleML 1.0 (OASIS, 30 Aug 2021): isomorphic deontic, defeasible, temporal, jurisdictional rules
- S2.5 secondary unknown https://doi.org/10.1145/5689.5920 | Sergot et al. encoded the UK British Nationality Act 1981 in Prolog (pioneering statutory logic programming)
- S2.6 primary 2023-02-06 https://arxiv.org/abs/2302.06100 | SARA benchmark: LLMs rely on memorised US tax law and fail on synthetic statutes
- S2.7 primary 2025-06-12 https://arxiv.org/abs/2506.08899 | Multi-stage LLM segmentation and refinement improves translation of regulations (Australian Telecom Code) into DDL
- S2.8 primary 2025-10-02 https://arxiv.org/abs/2510.03418 | LegalWiz models six legal-contradiction types; hybrid filtering/verification needed to curb false positives (~89.5% F1 on synthetic suites per worker)
- S2.9 secondary unknown https://www.constituteproject.org/constitution/Nepal_2016?lang=en | Nepal's 2015 Constitution: 35 Parts, 308 Articles, 9 Schedules; Art. 57 & Schedules 5-9 divide powers with federal supremacy (Art. 57(6))

## Claims
- C2.1 [high] {S2.1} Catala models rule/exception hierarchies via default logic, verifies its compiler in F*, and found bugs in French/US implementations; it is the most mature path for executable statutory rules.
- C2.2 [high] {S2.3} LogiKEy embeds deontic/preference logics in Isabelle/HOL via shallow semantical embeddings for GDPR CTD and normative balancing.
- C2.3 [high] {S2.4} LegalRuleML 1.0 (OASIS, 30 Aug 2021) is an XML interchange standard for isomorphic deontic, defeasible, temporal and jurisdictional rules; it is a format, not a reasoner.
- C2.4 [medium] {S2.6, S2.7} Zero-shot LLM-to-logic is unreliable: on SARA, LLMs rely on memorised law and fail on synthetic statutes; multi-stage segmentation/refinement improves DDL translation.
- C2.5 [medium] {S2.8} Naive NLI/LLM contradiction detectors get high recall but poor precision; contextual two-stage pipelines cut false positives, and cross-document conflicts remain harder, causing alert fatigue.
- C2.6 [high] {S2.9} Nepal's 2015 Constitution has 35 Parts, 308 Articles, 9 Schedules; Art. 57 & Schedules 5-9 divide powers with federal supremacy (Art. 57(6)).

## Against
- No peer-reviewed machine-checked proof of an entire national constitution exists in Lean, Coq or Isabelle (negative search result, not proof of absence). Open-textured rights and judicial balancing resist formalisation; the detectable-flaw list is strongest for rule-dense operational statutes (tax, benefits, compliance).
- Over-/under-inclusion requires external policy oracles or adjudicated cases; it is not decidable from the text alone.

## Gaps
- No public benchmark measures real-world false-positive rates across whole constitutions plus subordinate regulations.
- Unreviewed Lean 4 repositories claiming full national-code encodings lack independent legal-validity audits.
- Nepali-English translation nuances and unwritten judicial doctrines can turn benign provisions into false positives or hide real conflicts.