/-
  Slice F1 — basic types: the rounding readings and a division of a pool (`Split`).
-/
import LawsLean.Default

namespace LawsLean.F1

/-- Dispute F1-round (pending) -/
inductive Round | actSilent | largestRemainder | holderKeeps | floorAll
  deriving Repr, DecidableEq, Inhabited

/-- Dispute F1-dcc (pending) -/
inductive Dcc | notRecipient | coRecipient
  deriving Repr, DecidableEq, Inhabited

/-- A division of a pool among recipients, as the Act states it: recipient names in tie-break
    order (federation, then province, then local), numerators over `den`, and the holder of the
    money (who keeps the remainder under holder-keeps). -/
structure Split where
  names : List String
  num : List Int
  den : Int
  holder : Nat
  deriving Repr

end LawsLean.F1
