# Findings 2: codex worker — what has been checked, and a concrete Nepal pilot

## Sources
- S3.1 primary 2018-04-25 https://arxiv.org/pdf/1804.02929 | Isabelle/HOL GDPR experiment: the standard deontic encoding became inconsistent and entailed an arbitrary obligation; a dyadic encoding yielded the erasure obligation and a countermodel to the proposed retention obligation
- S3.2 secondary unknown https://www.mdpi.com/2813-0405/2/1/3 | LogiKEy reconstructs property-law arguments about appropriation of wild animals in Isabelle/HOL
- S3.3 secondary unknown https://link.springer.com/article/10.1007/s13218-024-00854-9 | SPINdle supports defeasible reasoning; a separate implementation encodes Defeasible Deontic Logic in ASP
- S3.4 secondary unknown https://www.doc.ic.ac.uk/~mpsha/ECExplained.pdf | The Event Calculus represents time-varying properties in terms of events that initiate/terminate them
- S3.5 primary 2021-08-30 https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.html | LegalRuleML Core 1.0 specifies a representation for legal rules and associated metadata
- S3.6 secondary unknown https://doi.org/10.1145/5689.5920 | Sergot et al. rendered a large part of the British Nationality Act 1981 executable using augmented Prolog
- S3.7 primary 2021-03-02 https://arxiv.org/abs/2103.03198 | Catala's core compilation steps were proved correct in F*, with statutory case studies in US tax and French benefits
- S3.8 primary unknown https://github.com/HIPERFIT/contracts | HIPERFIT publishes a Coq-certified implementation of a financial multiparty contract language
- S3.9 primary unknown https://arxiv.org/abs/2610.02792 | "Law And Order: Tax Law Autoformalization" reports 100% agreement on 51 held-out returns after repair vs 66% for the strongest LLM baseline
- S3.10 secondary unknown https://aclanthology.org/2026.emnlp-main.2011/ | SAT-generated disagreement scenarios exposed behavioural divergence across LLM formalisations of ten EU provisions
- S3.11 primary unknown https://lawcommission.gov.np/content/13437/nepal-s-constitution/ | Nepal Law Commission — official Nepali text of the Constitution (नेपालको संविधान)

## Claims
- C3.1 [high] {S3.1} In the Isabelle/HOL GDPR experiment the choice of deontic logic changes the consistency and countermodel results: a standard encoding became inconsistent and entailed an arbitrary obligation, while a dyadic encoding yielded the erasure obligation and a countermodel to the proposed retention obligation.
- C3.2 [high] {S3.7} Catala's core compilation steps were proved correct in F*, with statutory case studies in US tax and French benefits.
- C3.3 [high] {S3.6, S3.9} A large part of the British Nationality Act 1981 was rendered executable in augmented Prolog; a 2026 tax-autoformalisation preprint reports 100% cell/form-level agreement on 51 held-out returns after verification+repair vs 66% for the strongest LLM baseline.
- C3.4 [high] {S3.8} HIPERFIT publishes a Coq-certified implementation of a financial multiparty contract language.
- C3.5 [medium] {S3.10} A study of ten EU provisions found structural agreement between generated formalisations was essentially uncorrelated with agreement on case outcomes, so comparing outputs on concrete cases is part of translation review.
- C3.6 [high] {S3.11} The Nepal Law Commission publishes the official Nepali text of the Constitution; multiple English translations (official, unofficial, amended to 2020) exist and differ.

## Against
- The worker could not verify public proof artifacts for the named "Formalisations of Constitutions" or "Constitutionalism-4.0" projects, or a complete enacted constitution checked in Lean, Coq or Isabelle; the Lean deposit metadata was accessible but the original report and proof artifact were unavailable.
- A solver contradiction is not automatically a drafting defect: it can be a scope exception (e.g. the GDPR dyadic-vs-standard encoding difference). Over-/under-inclusion needs a separately justified reference rule or adjudicated cases.
- No transferable false-positive rate for legal-document flaw detection could be found.

## Gaps
- The exact titles, scope and artifacts of the named constitutional projects remain unverified.
- Nepal's subordinate instruments, amendment history and controlling decisions still require verification before drawing legal conclusions.
- Benchmarks on tax forms, contracts or selected EU provisions do not establish extraction reliability or false-positive rates for Nepal's Constitution.

## Pilot design (worker's proposal)
- Ingest and index the entire Constitution with stable clause IDs; for the first verification pass model a bounded slice (e.g. Articles 10-15, Article 1, and the Citizenship Act/Rules/amendments/controlling decisions at one declared snapshot).
- Align the official Nepali Gazette text with the Law Commission's English version for display; store versions, page/clause anchors, effective dates and unresolved references.
- Treat citizenship status, eligibility to acquire a status, and entitlement to a certificate as distinct predicates; represent parentage, tracing, domicile and foreign citizenship as typed facts; encode later conversion as a status transition.
- Negative control: test the apparent overlap between Art. 11(2)(b) and 11(7); evaluate the "notwithstanding" language, applicability conditions and proviso before calling it a conflict.
- Build a source-linked rule table with a bounded clingo or SMT backend; use a proof assistant for selected invariants if a replayable kernel proof adds value.
- Publish a static HTML report linking each finding to both source clauses, the formal rules, dated witness facts, the trace/solver artifact, and the strongest competing reading or exception that changes the result; include unresolved references and dismissed findings.
- Compare manual encoding, LLM draft alone, and LLM draft plus review using held-out scenarios; have two reviewers independently adjudicate real candidates and clean controls, with disagreement recorded; seed deleted exceptions, swapped modalities and changed thresholds to measure recall by fault type.