/- What the Lean backend reports as findings on the real chapter, printed for the gold-set evaluation
   (app/rulesolve/gold.py runs `lake env lean Findings.lean`): the C2 witness edges, the LGOA s11
   leaves no Schedule 8-9 item covers (narrow, broad), and whether a royalty column with no affected
   unit has no rule. -/
import LawsLean
open LawsLean LawsLean.C LawsLean.F1
#eval c2Witnesses.map (·.n)
#eval (uncovered .narrow).map (fun i => leafNames[i]!)
#eval (uncovered .broad).map (fun i => leafNames[i]!)
#eval (royalty .largestRemainder .notRecipient { pool := 500, provinces := [("P1", 1)], locals := [] }).isNone
#eval (royalty .largestRemainder .notRecipient { pool := 500, provinces := [], locals := [("L1", 1)] }).isNone
