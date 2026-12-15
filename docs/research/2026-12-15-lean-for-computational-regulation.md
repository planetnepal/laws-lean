# Can Lean 4 be central to computational regulation?

- **Date:** 2026-12-15
- **Questions:**
  1. Can Lean 4 be the primary representation for computational regulations, not only a
     verification add-on?
  2. How should a pilot comparing Lean 4, Z3, clingo and Catala be designed?
  3. Which provisions of Nepal's fiscal law make good pilot slices?
- **Method:** each question went independently to three sandboxed web workers. Their reports were
  reconciled claim by claim; a source repeated by several workers counts once. This note does not
  rely on `docs/RESEARCH.md`. It follows on from `docs/decisions/2026-12-15-approach-review.md`
  (finding 3).
- **Evidence quality:** most Lean-for-law evidence is from 2025–26. It consists of single-author
  repositories, often written with AI help and seldom reviewed by lawyers. Their numbers are
  self-reported; no worker rebuilt them. Where a claim rests on a search summary rather than a
  source that was read, this note says so.

## Answer

**Yes, Lean 4 can be the primary, executable representation of a computational regulation, under
conditions.** One Lean definition can serve as the calculator, the native binary, the browser
build and the subject of kernel-checked proofs. Several 2026 projects do exactly this. None has a
government deployment or a record across several years of amendments.

The conditions:
- amounts as integers in the smallest currency unit (paisa), with explicit rounding;
- rate tables kept as data parameterised by fiscal year;
- a small default-calculus library for exceptions;
- an independent oracle to test against;
- a generated, readable view for lawyers.

Lean is the weakest of the four tools on lawyer readability and on push-button counterexample
search. It is the strongest on guarantees that hold for every input, on a small trusted base,
and on having one artefact that both runs and is proved.

So the pilot is worth running, and its outcome is not foregone. Lean has to beat Catala on
assurance and Z3 on finding faults without losing on fidelity or effort.

## 1. Lean as the primary representation

| Concern | What the evidence shows | Confidence |
|---|---|---|
| Executable calculators in Lean | Several projects run their tax calculator in Lean: **uk-tax-lean** (UK tax and benefits, exact pence), **arniber21/ustax** (2024 US federal), **impots-lean** (23 French 2026 tax domains, 304 theorems with no unfinished proofs, 38,500 differential fuzz cases agreeing), **hukum-id-lean** (Indonesian income tax and deadlines). The **Law&Order** preprint generated over 10,000 lines of Lean from US tax forms and scored 100% on 51 held-out returns, against 66% for an LLM alone; a single run with a miscomputed refund line scored 35%. | Read in repos and paper; numbers self-reported |
| Faults these projects found | impots-lean reports a 101.1% marginal-rate plateau and a €1,313 employer-cost cliff. Dhaal shows Indian tax becomes non-monotone in take-home pay once the 4% cess is added. uk-tax-lean shows that pay rising by 1p can lose £3,988.61 of Carer's Allowance, so a universal "no cliff" theorem would be *false*. Only claim properties the law actually requires. | Read in repos |
| Translation errors still happen | uk-tax-lean awarded two benefit elements that cannot both apply to one claimant; comparison against PolicyEngine caught it. The Lean Law Map survey notes withdrawn findings and AI checks that no lawyer reviewed. | Read |
| Exceptions and defaults | Lean has no built-in default logic. **lean-law-core** implements a Catala-like default calculus in Lean: exceptions take precedence, competing exceptions raise a named conflict, otherwise the base rule applies or the result is empty. It is a small, buildable library, not a solver. | Source read by one worker; another found no Lean version |
| Money and rounding | `Float` is binary floating point and unusable for money. Projects use integer minor units or `Rat` (exact) with explicit floor/ceiling and tie rules. Lean has no standard decimal-money type. | Read in Lean source and docs |
| Automation | `decide` handles finite decidable facts. `omega` handles linear integer arithmetic, `simp` and case splits handle piecewise schedules, `linarith` handles linear real arithmetic. hukum-id-lean's monotonicity proof needed case splits, multiplication monotonicity, list induction and simp: feasible, but real proof engineering. `bv_decide` checks SAT proofs through verified LRAT certificates, but only for fixed-width bitvectors, and it adds the compiler to the trusted base. `polyrith` no longer works because its external service shut down. `lean-smt` is beta. Rounding, nonlinear phase-outs and variable divisors defeat the automatic tactics. | Read in Lean and Mathlib docs and sources |
| Counterexamples | **Plausible** does random property testing with shrinking. It is weaker than SMT on rare combinations of conditions, so Z3 stays the better fault finder. | Read |
| Browser | The workers' sources only seemed to conflict. Compiling **one computation's** generated C with Emscripten is small: uk-tax-lean reports 386 KB compressed, about 1 ms per calculation in Chrome and 105–120 ms startup, after two runtime fixes. Shipping the **Lean toolchain** to check proofs in the browser is about 16.5 MB gzipped plus libraries, and is experimental. For a static site: prove in CI, ship compiled calculators to the browser. | Repo measurements read; toolchain size from repo READMEs |
| Lawyer readability | Lean is not readable for lawyers. Catala was designed with lawyers and produces a literate PDF; its only comprehension study had 18 law graduates. No study compares Lean with Catala. | Read; small sample |
| Yearly amendments | No Lean legal model has a multi-year maintenance record. Rate-table edits are easy; structural amendments break proofs. Nepal's FY 2083/84 Finance Act restructured the individual income-tax schedule (see section 3), which makes a ready-made amendment test. | Inferred, plus Nepal evidence |

**The strongest alternative**, which two of three workers argued: keep the source of record in
Catala or another readable DSL, and use Lean or Z3 for proofs and differential tests. The ustax
project does this the other way round: Lean is the calculator, and Catala is the readable
specification and test oracle. The pilot should test both arrangements.

## 2. How to run the comparison

No published four-way benchmark of Lean 4, Z3, clingo and Catala on legislation exists. Lim et
al. 2022 compares SMT and ASP on defeasible rules and leaves empirical comparison as future work.
The design below follows the points all three workers made.

1. **Score each tool on what it is for**, on two separate leaderboards: competence and fiscal.
   - Catala is an executable language, not a verifier.
   - Lean is a proof assistant, not a push-button checker.
   - One overall winner would be a category mistake. The expected, untested pattern is clingo for
     competence, Z3 for finding faults, and Lean or Catala for fiscal calculation.
2. **Freeze a reference interpretation first.**
   - A pinned source version and clause IDs.
   - Two independent legal readings, reconciled, with genuinely disputed readings kept as
     alternatives.
   - No tool's encoding may serve as the oracle.
3. **Use the same source packet and cases for every tool.**
   - Boundary cases for every threshold (just below, at, just above), plus zero and extreme
     inputs.
   - Interacting exceptions, and an enumerable universe of competence cases.
   - Seeded errors: a reversed comparison, an omitted exception, an inverted priority, a swapped
     list entry.
   - **A surprise amendment:** re-encode for the next fiscal year and measure the cost.
4. **Measure fidelity first.**
   - Report correct, incorrect, indeterminate, inconsistent, timeout and unsupported separately.
   - Check satisfiability before any implication, so that no proof is vacuous.
   - Distinguish concrete execution, bounded exhaustive checking and unbounded proof.
5. **Measure effort and automation.** Person-hours per provision, manual proof steps, and how often
   automation failed. Report differences per provision; correlated generated cases are not
   independent observations.
6. **Measure the diagnostics.**
   - Counterexamples must be replayable.
   - Unsat cores are re-verified by removing each member; record whether a core is subset-minimal
     or minimum.
   - For clingo, xclingo gives explanations and clingo-explaid gives minimal unsatisfiable sets.
   - Ask whether a lawyer could act on the output.
7. **Measure deployment.**
   - Bundle size, cold start, and native-versus-browser result parity.
   - z3-solver's WebAssembly build needs SharedArrayBuffer, which means COOP/COEP headers on a
     static host. clingo-wasm has a single-thread fallback.
   - Keep browser execution separate from browser proof checking.
8. **Measure the trusted base.**
   - Lean: the kernel, with lean4lean as an independent checker.
   - Catala: the F*-proved core, but the OCaml and JavaScript passes are unverified.
   - Z3 and clingo: large and unverified, unless their certificates are checked.
9. **Pre-register what counts as decisive.**
   - Against a tool: a required construct that needs a meaning-distorting hack; missed seeded
     faults; several times the effort for no gain in assurance; a timeout at realistic scale; no
     working browser build when one is needed.
   - For Lean specifically: invariants kernel-checked with audited axioms and no unfinished
     proofs, at affordable amendment cost.
   - Against Lean: proof churn on a structural amendment, or a lawyer-facing view that cannot be
     generated.

**A known failure mode for each tool:**
- clingo: grounding blows up on currency and date ranges. Mitigate with clingcon, clingo-lpx or
  s(CASP).
- Z3: E-matching and model-based quantifier instantiation loop, and nonlinear arithmetic returns
  `unknown`.
- Catala: forbids recursion and cycles; its proof backend is experimental.
- Lean: needs manual proofs beyond decidable fragments; it has no defeasibility library of its own.

## 3. Nepal pilot candidates

All three workers ranked the same two candidates first. Primary texts for the current figures
were read by one worker only (codex, from IRD and MoF pages). Each figure must be checked against
the fetched Nepali text before it is encoded.

1. **Intergovernmental Fiscal Arrangement Act 2074.** Best fit; it links the two slices.
   - Section 6 splits VAT and excise on domestic production 70% federal, 15% provincial,
     15% local. Excise on imports is out of scope.
   - Section 7 and Schedule 4 split natural-resource royalties 50/25/25 to the *affected*
     province and local levels.
   - Changes are rare: the Commission reviews sharing bases every five years.
   - It implements Articles 59–60 and the tax allocation in Schedule 5, so it joins the
     competence slice to the fiscal slice.
   - Properties to prove: shares sum to the whole; allocations are never negative; rounding
     conserves the total; transfers are monthly.
   - A Kathmandu University conference paper claims the 15/15 split conflicts with the Act's
     Schedule 4. That is unverified, and a good first target for the tools.
2. **Income Tax Act 2058, Schedule 1, individual rates as amended by the Finance Acts.**
   - FY 2082/83 had separate individual and couple thresholds, rates of 1/10/20/30/36/39%, and
     surcharges on the 30% rate.
   - FY 2083/84 merged the two into one table: 1% to NPR 1,000,000, then 10/20/27/29%.
   - The 1% first band (social security tax) has exceptions: sole proprietors, pensions, and
     Social Security Fund contributors.
   - The 10% rebate applies only to resident women whose income is solely remuneration, so it is
     not a general gender rebate.
   - Properties: monotonicity, marginal-rate bounds, behaviour at band edges, rebate ordering.
     The 2082→2083 change is the surprise-amendment test.
   - IRD's English text runs only to Finance Act 2078; the current numbers are in Nepali only.
3. **NNRFC fiscal equalisation grants.** Later.
   - The formula weights are fiscal gap 70%, infrastructure 15%, human development 10% and
     inequality 5%.
   - MoF's FY 2083/84 provincial total (NPR 61.5032 billion) matches the Commission's figure,
     which makes it a verification target.
   - The grants depend on external data and recommendations that change every year.
4. **VAT Act 2052.** Weak fit. The arithmetic is trivial and the disputes are about
   classification. Finance Act 2083 also added gazetted lower rates such as 5%.

**Authoritative text:** the gazetted Nepali text prevails. Nepal Law Commission and IRD English
versions are reference translations, several of them out of date.

## Recommendation for the pilot protocol

- **Competence slice:** Article 57, Schedules 5–9 and the Article 58 residual clause, modelled as
  powers, disabilities and validity.
- **Fiscal slice:**
  - Intergovernmental Fiscal Arrangement Act sections 6–7 and Schedule 4 (conservation and the
    link between the two slices);
  - Income Tax Act Schedule 1 for FY 2082/83 and 2083/84 (monotonicity, band edges, the
    amendment test).
- **Arms:**
  - Lean 4 as the primary representation, with a default-calculus library and paisa arithmetic;
  - Z3;
  - clingo, on the competence slice and on the revenue-sharing part of the fiscal slice;
  - Catala on the fiscal slice, as the readable reference and differential oracle.
- **Tests:** official MoF and NNRFC published figures serve as external test cases where they
  exist.

## Sources

Lean-for-law repositories (2025–26, unreviewed; figures self-reported):
- https://github.com/devitltduk/uk-tax-lean (and `docs/findings.md`)
- https://github.com/arniber21/ustax
- https://github.com/benfavre/impots-lean
- https://github.com/thoriqakbar0/hukum-id-lean
- https://github.com/sayyadirfanali/dhaal
- https://github.com/CarterCole/lean-law-core
- https://github.com/lexifina/lean-tax-models
- Lean Law Map survey: https://lszoszk.github.io/lean-law-map/

Papers:
- Han et al., Law and Order: Tax Law Autoformalization (preprint, 2026). https://arxiv.org/abs/2610.02792
- Merigoux, Chataing, Protzenko, Catala (ICFP 2021). https://arxiv.org/abs/2103.03198
- Monat, Fromherz, Merigoux, legal date arithmetic in F* (2024). https://arxiv.org/abs/2403.08935
- Delaet, Merigoux, Fromherz, Catala as a proof platform (2022). https://inria.hal.science/hal-03447072
- Lim et al., Automating Defeasible Reasoning in Law (2022). https://arxiv.org/abs/2205.07335
- AWS Cedar, Lean as an executable specification twin (2024). https://arxiv.org/abs/2403.04651
- lean4lean, independent Lean typechecker. https://arxiv.org/abs/2403.14064

Tools:
- Lean reference (tactics, `#eval`, compilation). https://lean-lang.org/doc/reference/latest/
- bv_decide. https://lean-lang.org/doc/api/Lean/Elab/Tactic/BVDecide.html
- Plausible. https://github.com/leanprover-community/plausible
- lean-smt. https://github.com/ufmg-smite/lean-smt
- lean-auto. https://github.com/leanprover-community/lean-auto
- Mathlib polyrith status. https://github.com/leanprover-community/mathlib4/blob/master/Mathlib/Tactic/Polyrith.lean
- Lean in WebAssembly. https://github.com/Qedium/lean4-wasm
- Catala book. https://book.catala-lang.org/en/print.html
- Programming Z3. https://theory.stanford.edu/~nikolaj/programmingz3.html
- z3-solver (npm). https://www.npmjs.com/package/z3-solver
- clingo-wasm. https://github.com/domoritz/clingo-wasm
- xclingo. https://arxiv.org/abs/2009.10242
- clingo-explaid. https://github.com/potassco/clingo-explaid
- s(CASP). https://arxiv.org/abs/1804.11162
- LegalRuleML core specification. https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.html

Nepal (verify every figure against the fetched Nepali text):
- IRD, Finance Act 2083 publication. https://ird.gov.np/content/13566/economic-act--2083--date-of-publication-in/
- IRD, Income Tax Act 2058 as amended (2082). https://ird.gov.np/content/13405/income-tax-act--2058--as-amended-by/
- IRD, English Income Tax Act (through 2078). https://ird.gov.np/content/7792/theincometaxact20022058/
- IRD, VAT Act 2052 as amended. https://ird.gov.np/content/13407/value-added-tax-act--2052--as-amended/
- MoF, Intergovernmental Fiscal Arrangement Act 2074. https://www.mof.gov.np/content/99/intergovernment-finance-management-act--2074/
- NNRFC, the same Act. https://nnrfc.gov.np/content/52/interrior-finance-management-act--2074/
- NNRFC, FY 2083/84 recommendations. https://nnrfc.gov.np/content/211/recommendation-made-to-the-government-of-nepal/
- MoF, intergovernmental fiscal transfers 2083/84. https://www.mof.gov.np/content/1751/intergovernmental-financial-transfer-2083-84/
- Nepal Law Commission. https://lawcommission.gov.np/
- Kathmandu University, Challenges of Fiscal Federalism in Nepal (the unverified conflict claim). https://solconferences.ku.edu.np/wp-content/uploads/2023/10/Challenges-of-Fiscal-Federalism-in-Nepal.pdf
