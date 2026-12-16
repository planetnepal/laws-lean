/-
  Slice F2 properties for FY 2083/84 (protocol §5: F2a–F2f rerun on the amended table) and F2g,
  the year-over-year difference FY 2083/84 − FY 2082/83.
  Same tactic recipe as Props.lean (`f2auto`); every theorem is about `Status.tax … fy`, the
  function the executable runs.
-/
import LawsLean.F2.Props

namespace LawsLean.F2
set_option linter.unusedSectionVars false
set_option linter.unusedVariables false

local notation "Y4" => FY.fy2083_84

/-! ## Premises are satisfiable for FY 2083/84 -/

theorem premises_exempt_exists_8384 : (Status.indivExempt.tp 1 Y4).exempt = true := rfl
theorem premises_woman_exists_8384 :
    (Status.womanRemuneration.tp 1 Y4).womanRemunerationOnly = true ∧
    (Status.womanRemuneration.tp 1 Y4).isCouple = false := ⟨rfl, rfl⟩
theorem premises_couple_exists_8384 : (Status.coupleEmployment.tp 1 Y4).isCouple = true := rfl

/-! ## The deletion of §1(2): one table for individuals and couples (fy2083-84:sch1.1.2) -/

theorem couple_eq_indiv_8384 (y : Int) :
    Status.coupleEmployment.tax adopted y Y4 = Status.indivEmployment.tax adopted y Y4 := by f2auto
theorem coupleExempt_eq_indivExempt_8384 (y : Int) :
    Status.coupleExempt.tax adopted y Y4 = Status.indivExempt.tax adopted y Y4 := by f2auto

/-! ## F2a (L) -/

theorem f2a_zero_8384 : ∀ st ∈ Status.all, st.tax adopted 0 Y4 = 0 := by decide

theorem f2a_nonneg_indivEmployment_8384 (y : Int) (h : 0 ≤ y) : 0 ≤ Status.indivEmployment.tax adopted y Y4 := by f2auto
theorem f2a_nonneg_indivOther_8384 (y : Int) (h : 0 ≤ y) : 0 ≤ Status.indivOther.tax adopted y Y4 := by f2auto
theorem f2a_nonneg_indivExempt_8384 (y : Int) (h : 0 ≤ y) : 0 ≤ Status.indivExempt.tax adopted y Y4 := by f2auto
theorem f2a_nonneg_womanRem_8384 (y : Int) (h : 0 ≤ y) : 0 ≤ Status.womanRemuneration.tax adopted y Y4 := by f2auto
theorem f2a_nonneg_womanMixed_8384 (y : Int) (h : 0 ≤ y) : 0 ≤ Status.womanMixed.tax adopted y Y4 := by f2auto
theorem f2a_nonneg_coupleEmployment_8384 (y : Int) (h : 0 ≤ y) : 0 ≤ Status.coupleEmployment.tax adopted y Y4 := by f2auto
theorem f2a_nonneg_coupleExempt_8384 (y : Int) (h : 0 ≤ y) : 0 ≤ Status.coupleExempt.tax adopted y Y4 := by f2auto

/-! ## F2b (L): Rs 10,000 = 1% × 10 lakh; Rs 60,000 = 10,000 + 10% × 5 lakh;
    Rs 2,60,000 = 60,000 + 20% × 10 lakh -/

theorem f2b_8384 : sched8384.fixedConsistent = true := by decide
theorem bands_ordered_8384 :
    (0 < sched8384.E && sched8384.E < sched8384.B && sched8384.B < sched8384.C &&
     sched8384.C < sched8384.D && !sched8384.tier2) = true := by decide

/-! ## F2c (O): non-decreasing, FY 2083/84 -/

section mono
variable (y1 y2 : Int) (h0 : 0 ≤ y1) (h : y1 ≤ y2)
include h0 h
theorem f2c_indivEmployment_8384 : Status.indivEmployment.tax adopted y1 Y4 ≤ Status.indivEmployment.tax adopted y2 Y4 := by f2auto
theorem f2c_indivOther_8384 : Status.indivOther.tax adopted y1 Y4 ≤ Status.indivOther.tax adopted y2 Y4 := by f2auto
theorem f2c_indivExempt_8384 : Status.indivExempt.tax adopted y1 Y4 ≤ Status.indivExempt.tax adopted y2 Y4 := by f2auto
theorem f2c_womanRem_8384 : Status.womanRemuneration.tax adopted y1 Y4 ≤ Status.womanRemuneration.tax adopted y2 Y4 := by f2auto
theorem f2c_womanMixed_8384 : Status.womanMixed.tax adopted y1 Y4 ≤ Status.womanMixed.tax adopted y2 Y4 := by f2auto
theorem f2c_coupleEmployment_8384 : Status.coupleEmployment.tax adopted y1 Y4 ≤ Status.coupleEmployment.tax adopted y2 Y4 := by f2auto
theorem f2c_coupleExempt_8384 : Status.coupleExempt.tax adopted y1 Y4 ≤ Status.coupleExempt.tax adopted y2 Y4 := by f2auto
theorem f2c_indivOther_employmentOnly_8384 :
    Status.indivOther.tax {scope := .employmentOnly} y1 Y4 ≤ Status.indivOther.tax {scope := .employmentOnly} y2 Y4 := by f2auto
theorem f2c_indivOther_literalCliff_8384 :
    Status.indivOther.tax {scope := .literalCliff} y1 Y4 ≤ Status.indivOther.tax {scope := .literalCliff} y2 Y4 := by f2auto
theorem f2c_womanMixed_employmentOnly_8384 :
    Status.womanMixed.tax {scope := .employmentOnly} y1 Y4 ≤ Status.womanMixed.tax {scope := .employmentOnly} y2 Y4 := by f2auto
theorem f2c_womanMixed_literalCliff_8384 :
    Status.womanMixed.tax {scope := .literalCliff} y1 Y4 ≤ Status.womanMixed.tax {scope := .literalCliff} y2 Y4 := by f2auto
end mono

/-! ## F2d (O): top marginal rate 29% = 290 milli-paisa per paisa -/

section cliff
variable (y : Int) (h0 : 0 ≤ y)
include h0
theorem f2d_indivEmployment_8384 : Status.indivEmployment.tax adopted (y+1) Y4 - Status.indivEmployment.tax adopted y Y4 ≤ 290 := by f2auto
theorem f2d_indivOther_8384 : Status.indivOther.tax adopted (y+1) Y4 - Status.indivOther.tax adopted y Y4 ≤ 290 := by f2auto
theorem f2d_indivExempt_8384 : Status.indivExempt.tax adopted (y+1) Y4 - Status.indivExempt.tax adopted y Y4 ≤ 290 := by f2auto
theorem f2d_womanRem_8384 : Status.womanRemuneration.tax adopted (y+1) Y4 - Status.womanRemuneration.tax adopted y Y4 ≤ 290 := by f2auto
theorem f2d_womanMixed_8384 : Status.womanMixed.tax adopted (y+1) Y4 - Status.womanMixed.tax adopted y Y4 ≤ 290 := by f2auto
theorem f2d_coupleEmployment_8384 : Status.coupleEmployment.tax adopted (y+1) Y4 - Status.coupleEmployment.tax adopted y Y4 ≤ 290 := by f2auto
theorem f2d_coupleExempt_8384 : Status.coupleExempt.tax adopted (y+1) Y4 - Status.coupleExempt.tax adopted y Y4 ≤ 290 := by f2auto
end cliff

/-- F2d refuted for FY 2083/84 under literal-cliff (pending first-band-scope): an all-other income
    just over Rs 10 lakh jumps by Rs 10,000.  The law's wording on that reading, not rounding.
    Replay: `#eval Status.indivOther.tax {scope := .literalCliff} 100000001 .fy2083_84`. -/
theorem f2d_refuted_literalCliff_8384 :
    Status.indivOther.tax {scope := .literalCliff} 100000001 Y4 - Status.indivOther.tax {scope := .literalCliff} 100000000 Y4
      = 1000000100 := by decide

/-- …and under employment-only with the stated amounts carried (max end of the range). -/
theorem f2d_refuted_employmentOnly_8384 :
    Status.indivOther.tax {scope := .employmentOnly} 100000001 Y4 - Status.indivOther.tax {scope := .employmentOnly} 100000000 Y4
      = 1000000100 := by decide

/-! ## F2e (L): exemption saves exactly 1% × min(y, 10 lakh), individuals and couples -/

theorem f2e_indiv_8384 (y : Int) (h : 0 ≤ y) :
    Status.indivEmployment.tax adopted y Y4 - Status.indivExempt.tax adopted y Y4 = 10 * min y sched8384.E := by f2auto
theorem f2e_couple_8384 (y : Int) (h : 0 ≤ y) :
    Status.coupleEmployment.tax adopted y Y4 - Status.coupleExempt.tax adopted y Y4 = 10 * min y sched8384.E := by f2auto

/-! ## F2f (L): `f2f_only_eligible` (Props.lean) quantifies over every taxpayer, hence every
    table, so it already covers FY 2083/84.  Non-vacuity witness for the new table: -/

theorem f2f_applies_witness_8384 :
    Status.womanRemuneration.tax adopted 100000000 Y4 ≠ Status.indivEmployment.tax adopted 100000000 Y4 := by decide

/-! ## F2g (O): yoy = tax FY 2083/84 − tax FY 2082/83, same status and income.
  Result: zero up to the FY 2082/83 first-band edge (Rs 5 lakh individual statuses, Rs 6 lakh
  couple statuses), strictly negative above it; never positive. -/

def yoy (st : Status) (r : Readings) (y : Int) : Int := st.tax r y Y4 - st.tax r y

section yoy
variable (y : Int) (h0 : 0 ≤ y)
include h0

theorem f2g_zero_indivEmployment (h : y ≤ 50000000) : yoy .indivEmployment adopted y = 0 := by unfold yoy; f2auto
theorem f2g_zero_indivOther (h : y ≤ 50000000) : yoy .indivOther adopted y = 0 := by unfold yoy; f2auto
theorem f2g_zero_indivExempt (h : y ≤ 50000000) : yoy .indivExempt adopted y = 0 := by unfold yoy; f2auto
theorem f2g_zero_womanRem (h : y ≤ 50000000) : yoy .womanRemuneration adopted y = 0 := by unfold yoy; f2auto
theorem f2g_zero_womanMixed (h : y ≤ 50000000) : yoy .womanMixed adopted y = 0 := by unfold yoy; f2auto
theorem f2g_zero_coupleEmployment (h : y ≤ 60000000) : yoy .coupleEmployment adopted y = 0 := by unfold yoy; f2auto
theorem f2g_zero_coupleExempt (h : y ≤ 60000000) : yoy .coupleExempt adopted y = 0 := by unfold yoy; f2auto

theorem f2g_neg_indivEmployment (h : 50000000 < y) : yoy .indivEmployment adopted y < 0 := by unfold yoy; f2auto
theorem f2g_neg_indivOther (h : 50000000 < y) : yoy .indivOther adopted y < 0 := by unfold yoy; f2auto
theorem f2g_neg_indivExempt (h : 50000000 < y) : yoy .indivExempt adopted y < 0 := by unfold yoy; f2auto
theorem f2g_neg_womanRem (h : 50000000 < y) : yoy .womanRemuneration adopted y < 0 := by unfold yoy; f2auto
theorem f2g_neg_womanMixed (h : 50000000 < y) : yoy .womanMixed adopted y < 0 := by unfold yoy; f2auto
theorem f2g_neg_coupleEmployment (h : 60000000 < y) : yoy .coupleEmployment adopted y < 0 := by unfold yoy; f2auto
theorem f2g_neg_coupleExempt (h : 60000000 < y) : yoy .coupleExempt adopted y < 0 := by unfold yoy; f2auto

-- pending first-band-scope alternatives (statuses where they differ) and the surcharge alternative
theorem f2g_nonpos_indivOther_employmentOnly : yoy .indivOther {scope := .employmentOnly} y ≤ 0 := by unfold yoy; f2auto
theorem f2g_nonpos_indivOther_literalCliff : yoy .indivOther {scope := .literalCliff} y ≤ 0 := by unfold yoy; f2auto
theorem f2g_nonpos_womanMixed_employmentOnly : yoy .womanMixed {scope := .employmentOnly} y ≤ 0 := by unfold yoy; f2auto
theorem f2g_nonpos_womanMixed_literalCliff : yoy .womanMixed {scope := .literalCliff} y ≤ 0 := by unfold yoy; f2auto
theorem f2g_nonpos_indivEmployment_pp : yoy .indivEmployment {sur := .percentagePoints} y ≤ 0 := by unfold yoy; f2auto

/-- couple-one-exempt (a range): at either end of the apportionment gap, if the same apportionment
    is used in both years, the difference is never positive. -/
theorem f2g_nonpos_coupleOneExempt (e : Bool) :
    finalTax adopted (Status.coupleOneExempt.tp y Y4) e 0 - finalTax adopted (Status.coupleOneExempt.tp y) e 0 ≤ 0 := by
  cases e <;> f2auto
end yoy

/-- "No status pays more in FY 2083/84 at any income" (adopted readings, settled statuses). -/
theorem f2g_never_more (y : Int) (h0 : 0 ≤ y) :
    ∀ st ∈ [Status.indivEmployment, .indivOther, .indivExempt, .womanRemuneration, .womanMixed,
            .coupleEmployment, .coupleExempt], yoy st adopted y ≤ 0 := by
  intro st hst
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hst
  rcases hst with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
  · by_cases hy : y ≤ 50000000
    · first
      | (have := f2g_zero_indivEmployment y h0 hy; omega)
      | (have := f2g_zero_indivOther y h0 hy; omega)
      | (have := f2g_zero_indivExempt y h0 hy; omega)
      | (have := f2g_zero_womanRem y h0 hy; omega)
      | (have := f2g_zero_womanMixed y h0 hy; omega)
      | (have := f2g_zero_coupleEmployment y h0 (by omega); omega)
      | (have := f2g_zero_coupleExempt y h0 (by omega); omega)
    · first
      | (have := f2g_neg_indivEmployment y h0 (by omega); omega)
      | (have := f2g_neg_indivOther y h0 (by omega); omega)
      | (have := f2g_neg_indivExempt y h0 (by omega); omega)
      | (have := f2g_neg_womanRem y h0 (by omega); omega)
      | (have := f2g_neg_womanMixed y h0 (by omega); omega)
      | (by_cases hc : y ≤ 60000000
         · have := f2g_zero_coupleEmployment y h0 hc; omega
         · have := f2g_neg_coupleEmployment y h0 (by omega); omega)
      | (by_cases hc : y ≤ 60000000
         · have := f2g_zero_coupleExempt y h0 hc; omega
         · have := f2g_neg_coupleExempt y h0 (by omega); omega)

/-- The interpretation's worked year-over-year values (fy2083-84:formula), in milli-paisa. -/
theorem f2g_worked_values :
    [0, 50000000, 70000000, 100000000, 200000000, 500000000, 600000000].map
        (fun y => (yoy .indivEmployment adopted y, yoy .coupleEmployment adopted y)) =
      [(0, 0), (0, 0), (-1800000000, -900000000), (-7500000000, -5600000000),
       (-22500000000, -19600000000), (-51000000000, -48100000000), (-61000000000, -58100000000)] := by
  decide

end LawsLean.F2
