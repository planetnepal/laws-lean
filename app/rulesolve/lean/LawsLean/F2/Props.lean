/-
  Slice F2 properties (protocol §5: F2a–F2f; F2g needs FY 2083/84 and is not attempted).
  Every theorem is about `Status.tax`, the same function the executable runs.
  Tactic recipe: unfold, split every `if`, then `omega` (see `f2auto`).
-/
import LawsLean.F2.Model

namespace LawsLean.F2
set_option linter.unusedSectionVars false
set_option linter.unusedVariables false

/-- unfold the whole tax function for a concrete status, split every branch, close with omega -/
macro "f2auto" : tactic =>
  `(tactic| (simp [Status.tax, Status.tp, finalTax, bandTax, clauseAVal, clauseA, DTerm.eval,
                   combine, Taxpayer.y, indiv, couple, sched8384, Sched.forYear, taxM, s1, s2] at *
             repeat' split
             all_goals omega))

/-- the statuses with one settled answer (couple-one-exempt is a range; its two ends are
    couple-employment and couple-exempt, covered below) -/
abbrev adopted : Readings := {}

/-! ## Premises are satisfiable (no property below is vacuous) -/

theorem premises_income : ∃ y1 y2 : Int, 0 ≤ y1 ∧ y1 < y2 := ⟨0, 1, by decide, by decide⟩
theorem premises_exempt_exists : (Status.indivExempt.tp 1).exempt = true := rfl
theorem premises_woman_exists :
    (Status.womanRemuneration.tp 1).womanRemunerationOnly = true ∧
    (Status.womanRemuneration.tp 1).isCouple = false := ⟨rfl, rfl⟩

/-! ## F2a — tax(0) = 0 and tax ≥ 0 (L) -/

theorem f2a_zero : ∀ st ∈ Status.all, st.tax adopted 0 = 0 := by decide

theorem f2a_nonneg_indivEmployment (y : Int) (h : 0 ≤ y) : 0 ≤ Status.indivEmployment.tax adopted y := by f2auto
theorem f2a_nonneg_indivOther (y : Int) (h : 0 ≤ y) : 0 ≤ Status.indivOther.tax adopted y := by f2auto
theorem f2a_nonneg_indivExempt (y : Int) (h : 0 ≤ y) : 0 ≤ Status.indivExempt.tax adopted y := by f2auto
theorem f2a_nonneg_womanRem (y : Int) (h : 0 ≤ y) : 0 ≤ Status.womanRemuneration.tax adopted y := by f2auto
theorem f2a_nonneg_womanMixed (y : Int) (h : 0 ≤ y) : 0 ≤ Status.womanMixed.tax adopted y := by f2auto
theorem f2a_nonneg_coupleEmployment (y : Int) (h : 0 ≤ y) : 0 ≤ Status.coupleEmployment.tax adopted y := by f2auto
theorem f2a_nonneg_coupleExempt (y : Int) (h : 0 ≤ y) : 0 ≤ Status.coupleExempt.tax adopted y := by f2auto

/-! ## F2b — each stated fixed amount equals the lower bands at their rates (L)
  fixB = 1% × E ("as per clause (a)"), fixC = fixB + 10% × (B − E), fixD = fixC + 20% × (C − B).
  Checked on the band table itself (in milli-paisa). -/

def Sched.fixedConsistent (s : Sched) : Bool :=
  s.fixB * 1000 == s.rA * s.E && s.aPart == s.fixB &&
  s.fixC * 1000 == s.fixB * 1000 + s.rB * (s.B - s.E) &&
  s.fixD * 1000 == s.fixC * 1000 + s.rC * (s.C - s.B)

theorem f2b_indiv : indiv.fixedConsistent = true := by decide
theorem f2b_couple : couple.fixedConsistent = true := by decide

/-- well-formedness used by every band proof: the bands partition [0, ∞) in order -/
def Sched.ordered (s : Sched) : Bool := 0 < s.E && s.E < s.B && s.B < s.C && s.C < s.D && s.D < s.G
theorem bands_ordered : indiv.ordered = true ∧ couple.ordered = true := by decide

/-! ## F2c — tax is non-decreasing in income, every status (O; for FY 2082/83 only here) -/

section mono
variable (y1 y2 : Int) (h0 : 0 ≤ y1) (h : y1 ≤ y2)
include h0 h
theorem f2c_indivEmployment : Status.indivEmployment.tax adopted y1 ≤ Status.indivEmployment.tax adopted y2 := by f2auto
theorem f2c_indivOther : Status.indivOther.tax adopted y1 ≤ Status.indivOther.tax adopted y2 := by f2auto
theorem f2c_indivExempt : Status.indivExempt.tax adopted y1 ≤ Status.indivExempt.tax adopted y2 := by f2auto
theorem f2c_womanRem : Status.womanRemuneration.tax adopted y1 ≤ Status.womanRemuneration.tax adopted y2 := by f2auto
theorem f2c_womanMixed : Status.womanMixed.tax adopted y1 ≤ Status.womanMixed.tax adopted y2 := by f2auto
theorem f2c_coupleEmployment : Status.coupleEmployment.tax adopted y1 ≤ Status.coupleEmployment.tax adopted y2 := by f2auto
theorem f2c_coupleExempt : Status.coupleExempt.tax adopted y1 ≤ Status.coupleExempt.tax adopted y2 := by f2auto
-- the pending first-band-scope alternatives, for the statuses where they differ
theorem f2c_indivOther_employmentOnly :
    Status.indivOther.tax {scope := .employmentOnly} y1 ≤ Status.indivOther.tax {scope := .employmentOnly} y2 := by f2auto
theorem f2c_indivOther_literalCliff :
    Status.indivOther.tax {scope := .literalCliff} y1 ≤ Status.indivOther.tax {scope := .literalCliff} y2 := by f2auto
theorem f2c_womanMixed_employmentOnly :
    Status.womanMixed.tax {scope := .employmentOnly} y1 ≤ Status.womanMixed.tax {scope := .employmentOnly} y2 := by f2auto
theorem f2c_womanMixed_literalCliff :
    Status.womanMixed.tax {scope := .literalCliff} y1 ≤ Status.womanMixed.tax {scope := .literalCliff} y2 := by f2auto
-- the surcharge alternative (percentage-points)
theorem f2c_indivEmployment_pp :
    Status.indivEmployment.tax {sur := .percentagePoints} y1 ≤ Status.indivEmployment.tax {sur := .percentagePoints} y2 := by f2auto
end mono

/-! ## F2d — no cliff: tax(y+1) − tax(y) ≤ top marginal rate × 1 paisa (O)
  Top marginal rate under the adopted readings: 39% = 390 milli-paisa per paisa. -/

section cliff
variable (y : Int) (h0 : 0 ≤ y)
include h0
theorem f2d_indivEmployment : Status.indivEmployment.tax adopted (y+1) - Status.indivEmployment.tax adopted y ≤ 390 := by f2auto
theorem f2d_indivOther : Status.indivOther.tax adopted (y+1) - Status.indivOther.tax adopted y ≤ 390 := by f2auto
theorem f2d_indivExempt : Status.indivExempt.tax adopted (y+1) - Status.indivExempt.tax adopted y ≤ 390 := by f2auto
theorem f2d_womanRem : Status.womanRemuneration.tax adopted (y+1) - Status.womanRemuneration.tax adopted y ≤ 390 := by f2auto
theorem f2d_womanMixed : Status.womanMixed.tax adopted (y+1) - Status.womanMixed.tax adopted y ≤ 390 := by f2auto
theorem f2d_coupleEmployment : Status.coupleEmployment.tax adopted (y+1) - Status.coupleEmployment.tax adopted y ≤ 390 := by f2auto
theorem f2d_coupleExempt : Status.coupleExempt.tax adopted (y+1) - Status.coupleExempt.tax adopted y ≤ 390 := by f2auto
theorem f2d_indivEmployment_pp :
    Status.indivEmployment.tax {sur := .percentagePoints} (y+1) - Status.indivEmployment.tax {sur := .percentagePoints} y ≤ 600 := by f2auto
end cliff

/-- F2d refuted under the literal-cliff alternative of the (pending) first-band-scope dispute:
    an all-other income just over Rs 5 lakh jumps by Rs 5,000. Caused by the law's wording on
    that reading, not by rounding.  Replay: `lake env lean LawsLean/F2/Props.lean` or
    `#eval Status.indivOther.tax {scope := .literalCliff} 50000001`. -/
theorem f2d_refuted_literalCliff :
    Status.indivOther.tax {scope := .literalCliff} 50000001 - Status.indivOther.tax {scope := .literalCliff} 50000000
      = 500000100 := by decide

/-- F2d refuted under the employment-only alternative (pending), carry choice 0 (the stated
    fixed amounts carried unconditionally, the `max` end of the reported range): an all-other
    income pays 0 in band (a) and then the stated Rs 5,000 at the edge.  Caused by the law's
    wording on that reading, not by rounding.  With carry choice 1 (what (a) produced) there is
    no cliff: see `f2d_indivOther_employmentOnly_produced`. -/
theorem f2d_refuted_employmentOnly :
    Status.indivOther.tax {scope := .employmentOnly} 50000001 - Status.indivOther.tax {scope := .employmentOnly} 50000000
      = 500000100 := by decide

theorem f2d_indivOther_employmentOnly_produced (y : Int) (h0 : 0 ≤ y) :
    let p := fun y => Status.indivOther.tp y
    finalTax {scope := .employmentOnly} (p (y+1)) false 1 - finalTax {scope := .employmentOnly} (p y) false 1 ≤ 390 := by
  f2auto

/-- F2d refuted under the (signed-off, not adopted) whole-d-band surcharge-base alternative:
    Rs 60,000 cliff at Rs 20 lakh. -/
theorem f2d_refuted_wholeDBand :
    Status.indivEmployment.tax {base := .wholeDBand} 200000001 - Status.indivEmployment.tax {base := .wholeDBand} 200000000
      = 6000000360 := by decide

/-- F2c refuted under the tiers-exclusive alternative: tax falls by Rs 1,80,000 above Rs 50 lakh. -/
theorem f2c_refuted_tiersExclusive :
    Status.indivEmployment.tax {base := .tiersExclusive} 500000001 < Status.indivEmployment.tax {base := .tiersExclusive} 500000000 := by decide

/-! ## F2e — the first-band proviso lowers tax by exactly the 1% band amount (L) -/

theorem f2e_indiv (y : Int) (h : 0 ≤ y) :
    Status.indivEmployment.tax adopted y - Status.indivExempt.tax adopted y = 10 * min y indiv.E := by f2auto
theorem f2e_couple (y : Int) (h : 0 ≤ y) :
    Status.coupleEmployment.tax adopted y - Status.coupleExempt.tax adopted y = 10 * min y couple.E := by f2auto

/-! ## F2f — the women's rebate applies only to resident women whose income is solely remuneration (L)
  For every taxpayer and every reading: if the final tax differs from the band tax, the taxpayer is
  an eligible woman with individual status. Plus a witness that it does apply (non-vacuous). -/

theorem f2f_only_eligible (r : Readings) (p : Taxpayer) (e : Bool) (k : Nat)
    (hdiff : finalTax r p e k ≠ bandTax r p e k) :
    p.womanRemunerationOnly = true ∧ p.isCouple = false := by
  unfold finalTax at hdiff
  cases hw : p.womanRemunerationOnly <;> cases hc : p.isCouple <;>
    simp_all [DTerm.eval, combine]

theorem f2f_applies_witness :
    Status.womanRemuneration.tax adopted 100000000 ≠ Status.indivEmployment.tax adopted 100000000 := by decide

end LawsLean.F2
