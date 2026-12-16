/-
  Slice F1 properties (protocol §5: F1a, F1b, F1c), for every pool ≥ 0.
  Proved about `divide`, the function the executable runs, for the four provisions
  (s5.2 60/40, s6.2 70/15/15, s6A.2 60/40, s7.2 + Schedule 4 50/25/25) under both test-case
  conventions of the pending dispute F1-round; D-act-silent is the class `admissible`.
-/
import LawsLean.F1.Model

namespace LawsLean.F1
set_option linter.unusedVariables false

macro "f1auto" : tactic =>
  `(tactic| (simp [divide, largestRemainder, holderKeeps, floors, rems, rank, admissible,
                   s5_2, s6_2, s6a_2, s7_2, List.range, List.range.loop, List.filter_cons] at *
             repeat' split
             all_goals (try simp only [List.length_nil, List.length_cons] at *); all_goals omega))

/-! ## Premises satisfiable -/
theorem premises_pool : ∃ p : Int, 0 ≤ p ∧ p * 100 % 100 = 0 := ⟨1, by decide, by decide⟩

/-! ## F1c (first half) — the stated ratios are exactly 60/40, 70/15/15, 50/25/25 and sum to 100% -/
theorem f1c_ratios :
    s5_2.num = [40, 60] ∧ s6_2.num = [70, 15, 15] ∧ s6a_2.num = [60, 40] ∧ s7_2.num = [50, 25, 25] ∧
    s5_2.num.sum = 100 ∧ s6_2.num.sum = 100 ∧ s6a_2.num.sum = 100 ∧ s7_2.num.sum = 100 ∧
    s5_2.den = 100 ∧ s6_2.den = 100 ∧ s6a_2.den = 100 ∧ s7_2.den = 100 := by decide

/-! ## F1a — shares sum exactly to the pool, rounding included -/
section
variable (p : Int) (h : 0 ≤ p)
theorem f1a_lr_s5_2 : (divide .largestRemainder p s5_2).sum = p := by f1auto
theorem f1a_lr_s6_2 : (divide .largestRemainder p s6_2).sum = p := by f1auto
theorem f1a_lr_s6a_2 : (divide .largestRemainder p s6a_2).sum = p := by f1auto
theorem f1a_lr_s7_2 : (divide .largestRemainder p s7_2).sum = p := by f1auto
theorem f1a_hk_s5_2 : (divide .holderKeeps p s5_2).sum = p := by f1auto
theorem f1a_hk_s6_2 : (divide .holderKeeps p s6_2).sum = p := by f1auto
theorem f1a_hk_s6a_2 : (divide .holderKeeps p s6a_2).sum = p := by f1auto
theorem f1a_hk_s7_2 : (divide .holderKeeps p s7_2).sum = p := by f1auto

/-! ## F1c (second half) + D-act-silent non-vacuity — every share is within 1 paisa of exact.
  `admissible` is the D-act-silent class (conserves, ≥ 0, |share − exact| < 1 paisa); the
  largest-remainder allocation is in it for every pool, so the class is never empty. -/
theorem f1c_lr_s5_2 (h : 0 ≤ p) : admissible p s5_2 (divide .largestRemainder p s5_2) = true := by f1auto
theorem f1c_lr_s6_2 (h : 0 ≤ p) : admissible p s6_2 (divide .largestRemainder p s6_2) = true := by f1auto
theorem f1c_lr_s6a_2 (h : 0 ≤ p) : admissible p s6a_2 (divide .largestRemainder p s6a_2) = true := by f1auto
theorem f1c_lr_s7_2 (h : 0 ≤ p) : admissible p s7_2 (divide .largestRemainder p s7_2) = true := by f1auto
-- holder-keeps on the two-way splits stays within 1 paisa
theorem f1c_hk_s5_2 (h : 0 ≤ p) : admissible p s5_2 (divide .holderKeeps p s5_2) = true := by f1auto
theorem f1c_hk_s6a_2 (h : 0 ≤ p) : admissible p s6a_2 (divide .holderKeeps p s6a_2) = true := by f1auto

/-! ## F1b — each share ≥ 0 and monotone in the pool (largest remainder) -/
def monoAt (r : Round) (sp : Split) (p : Int) : Prop :=
  ∀ i, i < 3 → (divide r p sp).getD i 0 ≤ (divide r (p + 1) sp).getD i 0

theorem f1b_lr_s5_2 (h : 0 ≤ p) :
    (divide .largestRemainder p s5_2).getD 0 0 ≤ (divide .largestRemainder (p+1) s5_2).getD 0 0 ∧
    (divide .largestRemainder p s5_2).getD 1 0 ≤ (divide .largestRemainder (p+1) s5_2).getD 1 0 ∧
    0 ≤ (divide .largestRemainder p s5_2).getD 0 0 ∧ 0 ≤ (divide .largestRemainder p s5_2).getD 1 0 := by f1auto
theorem f1b_lr_s6a_2 (h : 0 ≤ p) :
    (divide .largestRemainder p s6a_2).getD 0 0 ≤ (divide .largestRemainder (p+1) s6a_2).getD 0 0 ∧
    (divide .largestRemainder p s6a_2).getD 1 0 ≤ (divide .largestRemainder (p+1) s6a_2).getD 1 0 ∧
    0 ≤ (divide .largestRemainder p s6a_2).getD 0 0 ∧ 0 ≤ (divide .largestRemainder p s6a_2).getD 1 0 := by f1auto
set_option maxHeartbeats 4000000 in
theorem f1b_lr_s6_2 (h : 0 ≤ p) :
    (divide .largestRemainder p s6_2).getD 0 0 ≤ (divide .largestRemainder (p+1) s6_2).getD 0 0 ∧
    (divide .largestRemainder p s6_2).getD 1 0 ≤ (divide .largestRemainder (p+1) s6_2).getD 1 0 ∧
    (divide .largestRemainder p s6_2).getD 2 0 ≤ (divide .largestRemainder (p+1) s6_2).getD 2 0 ∧
    0 ≤ (divide .largestRemainder p s6_2).getD 0 0 ∧ 0 ≤ (divide .largestRemainder p s6_2).getD 1 0 ∧
    0 ≤ (divide .largestRemainder p s6_2).getD 2 0 := by f1auto
set_option maxHeartbeats 4000000 in
theorem f1b_lr_s7_2 (h : 0 ≤ p) :
    (divide .largestRemainder p s7_2).getD 0 0 ≤ (divide .largestRemainder (p+1) s7_2).getD 0 0 ∧
    (divide .largestRemainder p s7_2).getD 1 0 ≤ (divide .largestRemainder (p+1) s7_2).getD 1 0 ∧
    (divide .largestRemainder p s7_2).getD 2 0 ≤ (divide .largestRemainder (p+1) s7_2).getD 2 0 ∧
    0 ≤ (divide .largestRemainder p s7_2).getD 0 0 ∧ 0 ≤ (divide .largestRemainder p s7_2).getD 1 0 ∧
    0 ≤ (divide .largestRemainder p s7_2).getD 2 0 := by f1auto
-- holder-keeps is monotone on the two-way splits
theorem f1b_hk_s5_2 (h : 0 ≤ p) :
    (divide .holderKeeps p s5_2).getD 0 0 ≤ (divide .holderKeeps (p+1) s5_2).getD 0 0 ∧
    (divide .holderKeeps p s5_2).getD 1 0 ≤ (divide .holderKeeps (p+1) s5_2).getD 1 0 ∧
    0 ≤ (divide .holderKeeps p s5_2).getD 0 0 ∧ 0 ≤ (divide .holderKeeps p s5_2).getD 1 0 := by f1auto
theorem f1b_hk_s6a_2 (h : 0 ≤ p) :
    (divide .holderKeeps p s6a_2).getD 0 0 ≤ (divide .holderKeeps (p+1) s6a_2).getD 0 0 ∧
    (divide .holderKeeps p s6a_2).getD 1 0 ≤ (divide .holderKeeps (p+1) s6a_2).getD 1 0 ∧
    0 ≤ (divide .holderKeeps p s6a_2).getD 0 0 ∧ 0 ≤ (divide .holderKeeps p s6a_2).getD 1 0 := by f1auto
end

/-! ## Refutations under holder-keeps on the three-way splits (artefacts of the rounding
  convention, not defects of the law; interpretation.md F1-round says to mark them so).
  Replay: `#eval divide .holderKeeps 19 s6_2` and `... 20 ...`. -/
theorem f1b_refuted_hk_s6_2 :
    (divide .holderKeeps 19 s6_2).getD 0 0 = 15 ∧ (divide .holderKeeps 20 s6_2).getD 0 0 = 14 := by decide
theorem f1c_refuted_hk_s6_2 : admissible 19 s6_2 (divide .holderKeeps 19 s6_2) = false := by decide
theorem f1b_refuted_hk_s7_2 :
    (divide .holderKeeps 3 s7_2).getD 0 0 = 3 ∧ (divide .holderKeeps 4 s7_2).getD 0 0 = 2 := by decide
theorem f1c_refuted_hk_s7_2 : admissible 3 s7_2 (divide .holderKeeps 3 s7_2) = false := by decide

/-! ## Royalty unit splits (external Commission weights): checked within a bound, not proved.
  For pools 0..400 and the weight vectors below, every largest-remainder unit split conserves
  its column and is within 1 paisa of exact. -/
def unitOk (amount : Int) (ws : List Int) : Bool :=
  admissible amount { names := ws.map (fun _ => ""), num := ws, den := ws.sum, holder := 0 }
    (unitSplit .largestRemainder amount ws)

def unitBoundCheck : Bool :=
  [[1], [3, 1], [1, 1, 1], [5, 3, 2], [2, 1], [3, 1, 1], [7, 0, 2]].all fun ws =>
    (List.range 401).all fun a => unitOk a ws

theorem royalty_units_bounded : unitBoundCheck = true := by decide +kernel

end LawsLean.F1
