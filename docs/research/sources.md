# Sources

Sources found while scoping or by the coordinator. Researchers log theirs in their own
`findings/` file, with ids that start with their brief number (S2.1, S2.2).

Format, one line per source:
`- S<id> <primary|secondary|derived> <published YYYY-MM-DD|unknown|-> <url|-> | <title or what it is>`

## Coordinator verification pass (2026-12-10)

Each arxiv id below was resolved to its abstract page and the title was confirmed to match the
paper the worker cited. Non-arxiv sources were fetched directly.

- S1 primary 2021-08-30 https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.html | OASIS LegalRuleML Core Specification Version 1.0 (XML interchange standard for legal rules: deontic operators, defeasibility, negation, jurisdiction/time metadata; not a reasoner)
- S2 primary 2021-03-02 https://arxiv.org/abs/2103.03198 | "Catala: A Programming Language for the Law" (default-logic DSL for statutes; compiler formalised in F*; applied to US tax code §121 and French family benefits, where it found a bug in the official implementation; SMT/Z3 backends)
- S3 primary 2019-03-26 https://arxiv.org/abs/1903.10187 | LogiKEy: shallow semantical embeddings of deontic/preference logics in Isabelle/HOL; mechanises GDPR contrary-to-duty fragments and normative balancing
- S4 primary 2020-06-18 https://arxiv.org/abs/2006.12789 | LogiKEy (Isabelle/HOL) value-oriented legal balancing, e.g. Pierson v. Post, via Sledgehammer/Nitpick
- S5 primary 2023-02-06 https://arxiv.org/abs/2302.06100 | "Can GPT-3 Perform Statutory Reasoning?" (SARA benchmark: GPT-3 relies on memorised US statutes and performs poorly on synthetic statutes it has not seen)
- S6 primary 2025-06-12 https://arxiv.org/abs/2506.08899 | "Toward Robust Legal Text Formalization into Defeasible Deontic Logic using LLMs" (multi-stage segmentation + refinement pipeline; two-stage refinement to improve logical consistency and coverage)
- S7 primary 2025-10-02 https://arxiv.org/abs/2510.03418 | "LegalWiz: A Multi-Agent Generation Framework for Contradiction Detection in Legal Documents" (models six legal-contradiction types; hybrid filtering/verification needed to curb false positives)
- S8 primary unknown https://arxiv.org/abs/2606.23913 | "Closing the Loop: Formally Verified Law as a Reward Signal for Self-Improving Legal AI" (cited by claude worker; id resolves, title confirmed)
- S9 primary unknown https://arxiv.org/abs/2604.14607 | "GDPR Auto-Formalization with AI Agents and Human Verification" (human-in-the-loop GDPR formalisation; cited by claude worker)
- S10 primary unknown https://arxiv.org/abs/2610.02792 | "Law And Order: Tax Law Autoformalization" (reports 100% cell/form-level agreement on 51 held-out returns after verification+repair vs 66% for strongest LLM baseline; cited by codex worker)
- S11 primary 2018-04-25 https://arxiv.org/pdf/1804.02929 | Isabelle/HOL GDPR demonstrator: standard deontic encoding becomes inconsistent and entails an arbitrary obligation; dyadic encoding yields the erasure obligation and a countermodel to the proposed retention obligation
- S12 secondary unknown https://doi.org/10.1145/5689.5920 | Sergot et al., "The Representation of Laws in Logic Programming" / British Nationality Act 1981 encoded in augmented Prolog (DOI resolves; ACM page returns 403 to bots)
- S13 secondary unknown https://arxiv.org/pdf/1910.07004 | NAI Suite: computer-assisted formalisation of legal texts and automated normative reasoning
- S14 secondary unknown https://hal.inria.fr/hal-03447072 | Catala proof-platform paper (HAL entry; redirect observed, not full-text verified this session)
- S15 primary unknown https://github.com/HIPERFIT/contracts | HIPERFIT: Coq-certified implementation of a formal financial multiparty contract language
- S16 secondary unknown https://www.doc.ic.ac.uk/~mpsha/ECExplained.pdf | "The Event Calculus Explained" (Kowalski & Sergot; models time-varying properties via events that initiate/terminate them)
- S17 secondary unknown https://link.springer.com/article/10.1007/s13218-024-00854-9 | AI & Law: SPINdle and a separate implementation encoding Defeasible Deontic Logic in answer-set programming
- S18 secondary unknown https://aclanthology.org/2025.nllp-1.4.pdf | Catala generation benchmark (proxy metrics; functional pass-rate evaluation deferred for lack of unit tests)
- S19 secondary unknown https://aclanthology.org/2026.emnlp-main.2011/ | SAT-generated disagreement scenarios exposing behavioural divergence across LLM formalisations of ten EU provisions
- S20 primary unknown https://lawcommission.gov.np/content/13437/nepal-s-constitution/ | Nepal Law Commission — official Nepali text of the Constitution of Nepal (नेपालको संविधान); 130 KB page confirmed served
- S21 secondary unknown https://www.constituteproject.org/constitution/Nepal_2016?lang=en | Constitute Project: Constitution of Nepal (unofficial translation; multiple English versions exist, incl. a 2020 amendment)
- S22 secondary unknown https://www.mdpi.com/2813-0405/2/1/3 | MDPI (Juris) paper on argumentation/defeasible reasoning representing conflicts among legal arguments (403 to bots; title not full-text verified)