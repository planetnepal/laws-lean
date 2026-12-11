---
question: How can formal verification (Lean/Coq/deontic/logic-programming) be applied to legal documents to detect logic flaws, contradictions and counter-arguments, and how would one stage an experiment producing a clickable verification report for the Constitution of Nepal and its regulations?
note: ../RESEARCH.md
started: 2026-12-10
status: open
rounds: 1
budget-rounds: 2
budget-sources: 60
---

## Scope

The question is how formal verification — proof assistants (Lean, Coq, Isabelle), deontic and
defeasible logics, logic programming and argumentation frameworks — can be applied to *legal
documents* to surface logic flaws (internal contradictions, circularity, gaps, conflicts between
provisions), and how one would stage an experiment that produces a **clickable verification report**
for the Constitution of Nepal and its subordinate regulations. The setting is Sandeep's own
capability-building: he wants to know whether this is feasible today, with which tools, what the
state of the art is, and what a concrete experiment would look like. The answer wanted is a
recommendation plus a staged plan. Assumptions: time frame is "as of late 2026"; the target legal
system is Nepal (a federal democratic republic with a 2015 constitution and multi-tier subordinate
regulations); the deliverable is a proof-of-concept verification report, not a production legal tool.

## Subquestions

- [ ] Q1: What is the state of the art in *formal methods for law* — which logics and tools model
  legal norms and reasoning (deontic/defeasible logic, answer set programming, argumentation
  frameworks, event calculus), and which are mature enough to encode real statutes?
- [ ] Q2: What has actually been *done* with proof assistants (Lean, Coq, Isabelle) on legal or
  normative text — e.g. machine-checked analyses of constitutions, the "Formalisations of
  Constitutions"/Constitutionalism-4.0 projects, EU/UK statute verification, and prior attempts to
  verify constitutions — and what were the results and limits?
- [ ] Q3: What specific kinds of logic flaws in legal documents can formal verification actually
  detect (internal contradictions, cross-provision conflicts, circularity, gaps, ambiguity,
  non-monotonicity/defeasibility, over/under-inclusion), and what are the known limits and false
  positives of such tools?
- [ ] Q4: How does one turn a *legal document* (natural-language constitution + regulations) into a
  machine-checkable formal representation in the first place — what is the current practice for
  extraction (NLP/LLM-to-logic), what representation languages exist (LegalRuleML, deontic
  DSLs), and how reliable is that translation?
- [ ] Q5: What is the concrete, feasible design of an *experiment* that produces a clickable
  verification report flagging flaws and counter-arguments in the Constitution of Nepal and its
  regulations — what source texts exist (official Nepali/English constitutional text), what would the
  pipeline be, and what would the report surface look like?

## What would change the answer

- If no mature tool can encode deontic/defeasible legal reasoning end-to-end, the experiment would
  have to be scoped as a *prototype* built from a logic-programming/ASP stack rather than a
  proof-assistant one, and the "verification" would be advisory rather than sound.
- If the translation from natural language to formal logic is itself unreliable (state of the art in
  "formalising law" is low-fidelity), the value of the experiment shifts toward detecting
  *contradictions and conflicts* (which are mechanically checkable) rather than "verifying validity".
- If prior work already exists specifically on South Asian / Nepali constitutional formalisation,
  the experiment should build on it rather than start cold.

## Log

- 2026-12-10: Run opened. Knowledge base searched (`kb.py find`) — no note covers formal verification
  of legal documents; this is fresh ground. Three isolated web workers dispatched for round 1 on the
  central question and its subquestions (state of the art, prior proof-assistant work, detectable
  flaw classes, NL-to-logic translation, and the Nepal-specific experiment design).